import os
import logging
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from openai import AzureOpenAI
from typing import List, Tuple

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnterpriseRAGSystem:
    def __init__(self, config: dict):
        """Initialize RAG system with Azure services"""
        try:
            self.credential = DefaultAzureCredential()
            
            self.search_client = SearchClient(
                endpoint=config['search_endpoint'],
                index_name=config['index_name'],
                credential=self.credential
            )
            
            self.openai_client = AzureOpenAI(
                api_key=config['openai_key'],
                api_version=config['api_version'],
                azure_endpoint=config['openai_endpoint'],
            )
            
            self.config = config
            logger.info("✓ RAG system initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize RAG system: {str(e)}")
            raise

    def semantic_search_with_citations(
        self, 
        query: str, 
        top_k: int = 5
    ) -> Tuple[str, List[dict]]:
        """Perform semantic search and return answer with citations"""
        
        try:
            results = self.search_client.search(
                search_text=query,
                top=top_k,
                select=["id", "content", "source", "metadata_storage_path", "created_on"]
            )
            
            documents = []
            citations = []
            
            for idx, result in enumerate(results):
                documents.append(result['content'])
                
                citations.append({
                    'id': f"[{idx+1}]",
                    'source': result.get('source', 'Unknown'),
                    'path': result.get('metadata_storage_path', ''),
                    'date': result.get('created_on', '')
                })
            
            if not documents:
                return "No relevant documents found.", []
            
            context = "\n\n".join([f"[{i+1}] {doc}" for i, doc in enumerate(documents)])
            
            prompt = f"""Based on the following context, answer the question concisely.
Include citation numbers [1], [2], etc. where information comes from.

Context:
{context}

Question: {query}

Provide a clear, accurate answer with citations:"""
            
            response = self.openai_client.chat.completions.create(
                model=self.config['deployment_name'],
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=1000
            )
            
            answer = response.choices[0].message.content
            logger.info(f"✓ Query processed: {query[:50]}...")
            
            return answer, citations
            
        except Exception as e:
            logger.error(f"Search error: {str(e)}")
            raise

    def _index_document(self, document: dict) -> None:
        """Index a single document"""
        try:
            search_doc = {
                'id': document.get('id', str(hash(document.get('content', '')))),
                'content': document.get('content', ''),
                'source': document.get('source', 'unknown'),
                'metadata_storage_path': document.get('path', ''),
                'created_on': document.get('date', ''),
                'type': document.get('type', 'general')
            }
            
            self.search_client.upload_documents(documents=[search_doc])
            logger.info(f"✓ Document indexed: {search_doc['id']}")
            
        except Exception as e:
            logger.error(f"Indexing error: {str(e)}")
            raise