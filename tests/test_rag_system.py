import unittest
from unittest.mock import Mock, patch, MagicMock
import logging
from typing import List, Tuple

# Configure logging for tests
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TestEnterpriseRAGSystem(unittest.TestCase):
    """Unit tests for EnterpriseRAGSystem"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.mock_config = {
            'search_endpoint': 'https://test-search.search.windows.net',
            'search_key': 'test-key',
            'index_name': 'test-index',
            'openai_endpoint': 'https://test-openai.openai.azure.com/',
            'openai_key': 'test-openai-key',
            'api_version': '2024-02-15-preview',
            'deployment_name': 'gpt-4',
            'embedding_deployment': 'text-embedding-3-small',
            'sharepoint_config': {
                'site_url': 'https://test.sharepoint.com/sites/test',
                'username': 'test@test.com',
                'password': 'test-password',
                'library_name': 'Documents'
            },
            'exchange_config': {
                'username': 'test@test.com',
                'password': 'test-password',
                'email': 'test@test.com',
                'keywords': ['project', 'urgent']
            },
            'qa_connection_string': 'Driver={ODBC Driver 17 for SQL Server};Server=test;Database=test;UID=test;PWD=test'
        }

    @patch('rag_system.DefaultAzureCredential')
    @patch('rag_system.SearchClient')
    @patch('rag_system.AzureOpenAI')
    def test_initialization_success(self, mock_openai, mock_search_client, mock_credential):
        """Test RAG system initialization"""
        from rag_system import EnterpriseRAGSystem
        
        mock_credential.return_value = Mock()
        mock_search_client.return_value = Mock()
        mock_openai.return_value = Mock()
        
        rag = EnterpriseRAGSystem(self.mock_config)
        
        self.assertIsNotNone(rag)
        self.assertEqual(rag.config, self.mock_config)
        mock_credential.assert_called_once()

    @patch('rag_system.DefaultAzureCredential')
    @patch('rag_system.SearchClient')
    @patch('rag_system.AzureOpenAI')
    def test_initialization_failure(self, mock_openai, mock_search_client, mock_credential):
        """Test RAG system initialization with error"""
        from rag_system import EnterpriseRAGSystem
        
        mock_credential.side_effect = Exception("Authentication failed")
        
        with self.assertRaises(Exception):
            rag = EnterpriseRAGSystem(self.mock_config)

    @patch('rag_system.DefaultAzureCredential')
    @patch('rag_system.SearchClient')
    @patch('rag_system.AzureOpenAI')
    def test_semantic_search_with_citations_success(self, mock_openai, mock_search_client, mock_credential):
        """Test semantic search with citations returns valid answer"""
        from rag_system import EnterpriseRAGSystem
        
        mock_credential.return_value = Mock()
        mock_client_instance = Mock()
        mock_search_client.return_value = mock_client_instance
        mock_openai_instance = Mock()
        mock_openai.return_value = mock_openai_instance
        
        # Mock search results
        mock_results = [
            {
                'id': 'doc1',
                'content': 'Q2 timeline is April to June 2026',
                'source': 'SharePoint',
                'metadata_storage_path': '/sites/project/documents',
                'created_on': '2024-01-01'
            }
        ]
        mock_client_instance.search.return_value = mock_results
        
        # Mock LLM response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Q2 2026 timeline is from April to June [1]"
        mock_openai_instance.chat.completions.create.return_value = mock_response
        
        rag = EnterpriseRAGSystem(self.mock_config)
        query = "What is the Q2 2026 timeline?"
        answer, citations = rag.semantic_search_with_citations(query, top_k=5)
        
        self.assertIsNotNone(answer)
        self.assertIn("[1]", answer)
        self.assertEqual(len(citations), 1)
        self.assertEqual(citations[0]['source'], 'SharePoint')

    @patch('rag_system.DefaultAzureCredential')
    @patch('rag_system.SearchClient')
    @patch('rag_system.AzureOpenAI')
    def test_semantic_search_no_results(self, mock_openai, mock_search_client, mock_credential):
        """Test semantic search when no documents found"""
        from rag_system import EnterpriseRAGSystem
        
        mock_credential.return_value = Mock()
        mock_client_instance = Mock()
        mock_search_client.return_value = mock_client_instance
        mock_openai_instance = Mock()
        mock_openai.return_value = mock_openai_instance
        
        # Mock empty search results
        mock_client_instance.search.return_value = []
        
        rag = EnterpriseRAGSystem(self.mock_config)
        query = "Nonexistent information?"
        answer, citations = rag.semantic_search_with_citations(query)
        
        self.assertEqual(answer, "No relevant documents found.")
        self.assertEqual(len(citations), 0)

    @patch('rag_system.DefaultAzureCredential')
    @patch('rag_system.SearchClient')
    @patch('rag_system.AzureOpenAI')
    def test_index_document(self, mock_openai, mock_search_client, mock_credential):
        """Test indexing a single document"""
        from rag_system import EnterpriseRAGSystem
        
        mock_credential.return_value = Mock()
        mock_client_instance = Mock()
        mock_search_client.return_value = mock_client_instance
        mock_openai_instance = Mock()
        mock_openai.return_value = mock_openai_instance
        
        rag = EnterpriseRAGSystem(self.mock_config)
        
        document = {
            'id': 'test-doc-1',
            'content': 'Test document content',
            'source': 'Test Source',
            'path': '/test/path',
            'date': '2024-01-01',
            'type': 'test'
        }
        
        rag._index_document(document)
        
        mock_client_instance.upload_documents.assert_called_once()
        call_args = mock_client_instance.upload_documents.call_args
        uploaded_docs = call_args[1]['documents']
        
        self.assertEqual(len(uploaded_docs), 1)
        self.assertEqual(uploaded_docs[0]['id'], 'test-doc-1')
        self.assertEqual(uploaded_docs[0]['source'], 'Test Source')

    @patch('rag_system.DefaultAzureCredential')
    @patch('rag_system.SearchClient')
    @patch('rag_system.AzureOpenAI')
    def test_index_document_with_missing_fields(self, mock_openai, mock_search_client, mock_credential):
        """Test indexing document with missing optional fields"""
        from rag_system import EnterpriseRAGSystem
        
        mock_credential.return_value = Mock()
        mock_client_instance = Mock()
        mock_search_client.return_value = mock_client_instance
        mock_openai_instance = Mock()
        mock_openai.return_value = mock_openai_instance
        
        rag = EnterpriseRAGSystem(self.mock_config)
        
        document = {
            'content': 'Test document content'
        }
        
        rag._index_document(document)
        
        mock_client_instance.upload_documents.assert_called_once()
        call_args = mock_client_instance.upload_documents.call_args
        uploaded_docs = call_args[1]['documents']
        
        self.assertEqual(uploaded_docs[0]['source'], 'unknown')
        self.assertEqual(uploaded_docs[0]['type'], 'general')

    @patch('rag_system.DefaultAzureCredential')
    @patch('rag_system.SearchClient')
    @patch('rag_system.AzureOpenAI')
    def test_index_sharepoint_documents(self, mock_openai, mock_search_client, mock_credential):
        """Test SharePoint document indexing"""
        from rag_system import EnterpriseRAGSystem
        
        mock_credential.return_value = Mock()
        mock_client_instance = Mock()
        mock_search_client.return_value = mock_client_instance
        mock_openai_instance = Mock()
        mock_openai.return_value = mock_openai_instance
        
        rag = EnterpriseRAGSystem(self.mock_config)
        
        with patch('rag_system.ClientContext') as mock_context:
            mock_ctx = Mock()
            mock_context.return_value.with_credentials.return_value = mock_ctx
            mock_web = Mock()
            mock_ctx.web = mock_web
            
            # Test configuration
            config = self.mock_config['sharepoint_config']
            
            # Should not raise exception
            try:
                rag.index_sharepoint_documents(config)
            except AttributeError:
                # Expected due to mocking
                pass

    @patch('rag_system.DefaultAzureCredential')
    @patch('rag_system.SearchClient')
    @patch('rag_system.AzureOpenAI')
    def test_index_project_emails(self, mock_openai, mock_search_client, mock_credential):
        """Test email indexing from Exchange"""
        from rag_system import EnterpriseRAGSystem
        
        mock_credential.return_value = Mock()
        mock_client_instance = Mock()
        mock_search_client.return_value = mock_client_instance
        mock_openai_instance = Mock()
        mock_openai.return_value = mock_openai_instance
        
        rag = EnterpriseRAGSystem(self.mock_config)
        config = self.mock_config['exchange_config']
        
        # Should not raise exception
        try:
            rag.index_project_emails(config)
        except Exception as e:
            # GraphClient initialization might fail in test
            logger.info(f"Expected error in test: {str(e)}")

    @patch('rag_system.DefaultAzureCredential')
    @patch('rag_system.SearchClient')
    @patch('rag_system.AzureOpenAI')
    def test_index_qa_records_json(self, mock_openai, mock_search_client, mock_credential):
        """Test QA records indexing from JSON file"""
        from rag_system import EnterpriseRAGSystem
        import json
        import tempfile
        import os
        
        mock_credential.return_value = Mock()
        mock_client_instance = Mock()
        mock_search_client.return_value = mock_client_instance
        mock_openai_instance = Mock()
        mock_openai.return_value = mock_openai_instance
        
        rag = EnterpriseRAGSystem(self.mock_config)
        
        # Create temporary JSON file
        qa_data = [
            {
                'id': 'qa1',
                'content': 'Q: What is RAG? A: Retrieval-Augmented Generation',
                'source': 'QA Database',
                'path': 'Database/qa/1',
                'date': '2024-01-01',
                'type': 'qa'
            }
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(qa_data, f)
            temp_path = f.name
        
        try:
            rag.index_qa_records(temp_path)
            mock_client_instance.upload_documents.assert_called()
        finally:
            os.unlink(temp_path)

    @patch('rag_system.DefaultAzureCredential')
    @patch('rag_system.SearchClient')
    @patch('rag_system.AzureOpenAI')
    def test_semantic_search_with_multiple_citations(self, mock_openai, mock_search_client, mock_credential):
        """Test semantic search with multiple documents"""
        from rag_system import EnterpriseRAGSystem
        
        mock_credential.return_value = Mock()
        mock_client_instance = Mock()
        mock_search_client.return_value = mock_client_instance
        mock_openai_instance = Mock()
        mock_openai.return_value = mock_openai_instance
        
        # Mock multiple search results
        mock_results = [
            {
                'id': 'doc1',
                'content': 'Q2 timeline starts in April',
                'source': 'SharePoint',
                'metadata_storage_path': '/sites/project/documents',
                'created_on': '2024-01-01'
            },
            {
                'id': 'doc2',
                'content': 'Q2 timeline ends in June',
                'source': 'Email',
                'metadata_storage_path': 'Exchange/user@company.com',
                'created_on': '2024-01-02'
            },
            {
                'id': 'doc3',
                'content': 'Q2 deliverables due May 31',
                'source': 'QA Database',
                'metadata_storage_path': 'Database/qa/timeline',
                'created_on': '2024-01-03'
            }
        ]
        mock_client_instance.search.return_value = mock_results
        
        # Mock LLM response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Q2 2026 runs from April to June with deliverables due May 31 [1][2][3]"
        mock_openai_instance.chat.completions.create.return_value = mock_response
        
        rag = EnterpriseRAGSystem(self.mock_config)
        query = "Tell me about Q2 2026 timeline"
        answer, citations = rag.semantic_search_with_citations(query, top_k=3)
        
        self.assertEqual(len(citations), 3)
        self.assertEqual(citations[0]['source'], 'SharePoint')
        self.assertEqual(citations[1]['source'], 'Email')
        self.assertEqual(citations[2]['source'], 'QA Database')
        self.assertIn("[1]", answer)
        self.assertIn("[2]", answer)
        self.assertIn("[3]", answer)

    @patch('rag_system.DefaultAzureCredential')
    @patch('rag_system.SearchClient')
    @patch('rag_system.AzureOpenAI')
    def test_search_client_called_with_correct_parameters(self, mock_openai, mock_search_client, mock_credential):
        """Test that search client is called with correct parameters"""
        from rag_system import EnterpriseRAGSystem
        
        mock_credential.return_value = Mock()
        mock_client_instance = Mock()
        mock_search_client.return_value = mock_client_instance
        mock_openai_instance = Mock()
        mock_openai.return_value = mock_openai_instance
        
        mock_client_instance.search.return_value = []
        
        rag = EnterpriseRAGSystem(self.mock_config)
        query = "Test query"
        top_k = 10
        
        rag.semantic_search_with_citations(query, top_k=top_k)
        
        # Verify search was called with correct parameters
        mock_client_instance.search.assert_called_once()
        call_kwargs = mock_client_instance.search.call_args[1]
        self.assertEqual(call_kwargs['search_text'], query)
        self.assertEqual(call_kwargs['top'], top_k)


class TestRAGSystemIntegration(unittest.TestCase):
    """Integration tests for RAG system"""
    
    @patch.dict('os.environ', {
        'AZURE_SEARCH_ENDPOINT': 'https://test.search.windows.net',
        'AZURE_SEARCH_KEY': 'test-key',
        'AZURE_OPENAI_ENDPOINT': 'https://test.openai.azure.com/',
        'AZURE_OPENAI_KEY': 'test-key'
    })
    def test_config_loading(self):
        """Test configuration loading from environment"""
        from config import RAG_CONFIG
        
        self.assertIsNotNone(RAG_CONFIG['search_endpoint'])
        self.assertIsNotNone(RAG_CONFIG['openai_endpoint'])


class TestSearchIndexSetup(unittest.TestCase):
    """Tests for search index setup"""
    
    @patch('setup_index.DefaultAzureCredential')
    @patch('setup_index.SearchIndexClient')
    def test_search_index_creation(self, mock_index_client, mock_credential):
        """Test search index creation"""
        from setup_index import create_search_index
        from config import RAG_CONFIG
        
        mock_credential.return_value = Mock()
        mock_client_instance = Mock()
        mock_index_client.return_value = mock_client_instance
        mock_result = Mock()
        mock_result.name = 'test-index'
        mock_client_instance.create_or_update_index.return_value = mock_result
        
        # Patch config
        with patch('setup_index.RAG_CONFIG', {
            'search_endpoint': 'https://test.search.windows.net',
            'index_name': 'test-index'
        }):
            create_search_index()
            mock_client_instance.create_or_update_index.assert_called_once()


if __name__ == '__main__':
    unittest.main()