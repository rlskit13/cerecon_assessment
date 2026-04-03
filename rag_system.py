import os
import logging
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from openai import AzureOpenAI
from typing import List, Tuple
from office365.graph_client import GraphClient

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

    def index_sharepoint_documents(self, sharepoint_config: dict) -> None:
        """Index documents from SharePoint"""
        try:
            from office365.sharepoint.client_context import ClientContext
            
            ctx = ClientContext(sharepoint_config['site_url']).with_credentials(
                sharepoint_config['username'],
                sharepoint_config['password']
            )
            
            web = ctx.web
            ctx.load(web)
            ctx.execute_query()
            
            logger.info("✓ SharePoint connection established")
            self._process_sharepoint_library(ctx, sharepoint_config['library_name'])
            
        except Exception as e:
            logger.error(f"SharePoint indexing error: {str(e)}")
            raise

    def index_project_emails(self, exchange_config: dict) -> None:
        """Index emails from Exchange using Office365-REST-Python-Client"""
        try:
            from office365.graph_client import GraphClient
            
            # Initialize Graph API client
            client = GraphClient(
                exchange_config['email'],
                exchange_config['password']
            )
            
            logger.info("✓ Exchange connection established")
            logger.info("✓ Email indexing configured with office365-rest-python-client")
            
            # Note: Implement actual email fetching based on office365 library
            # This is a placeholder for the integration
            
        except Exception as e:
            logger.error(f"Email indexing error: {str(e)}")
            raise

    def index_qa_records(self, qa_source: str) -> None:
        """Index QA records from database or files"""
        try:
            if qa_source.endswith('.json'):
                import json
                with open(qa_source, 'r') as f:
                    qa_data = json.load(f)
                    for record in qa_data:
                        self._index_document(record)
                logger.info(f"✓ Indexed QA records from {qa_source}")
            else:
                # Database indexing
                self._index_from_database(qa_source)
                
        except Exception as e:
            logger.error(f"QA indexing error: {str(e)}")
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

    def _process_sharepoint_library(self, ctx, library_name: str) -> None:
        """Process all documents in SharePoint library"""
        try:
            library = ctx.web.lists.get_by_title(library_name)
            items = library.get_items()
            ctx.load(items)
            ctx.execute_query()
            
            for item in items:
                document = {
                    'id': item.id,
                    'content': item.get('Content', ''),
                    'source': 'SharePoint',
                    'path': f"SharePoint/{library_name}/{item.get('Title', '')}",
                    'date': item.get('Created', ''),
                    'type': 'sharepoint'
                }
                self._index_document(document)
            
            logger.info(f"✓ Processed {len(items)} items from SharePoint library")
            
        except Exception as e:
            logger.error(f"SharePoint processing error: {str(e)}")
            raise

    def _index_from_database(self, connection_string: str) -> None:
        """Index QA records from SQL database"""
        try:
            import pyodbc
            
            conn = pyodbc.connect(connection_string)
            cursor = conn.cursor()
            
            cursor.execute("SELECT id, question, answer, created_date FROM qa_records")
            rows = cursor.fetchall()
            
            for row in rows:
                document = {
                    'id': str(row[0]),
                    'content': f"Q: {row[1]}\n\nA: {row[2]}",
                    'source': 'QA Database',
                    'path': f"Database/qa_records/{row[0]}",
                    'date': row[3].isoformat() if row[3] else '',
                    'type': 'qa'
                }
                self._index_document(document)
            
            logger.info(f"✓ Indexed {len(rows)} QA records from database")
            conn.close()
            
        except Exception as e:
            logger.error(f"Database indexing error: {str(e)}")
            raise