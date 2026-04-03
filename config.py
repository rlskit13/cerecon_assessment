import os
from dotenv import load_dotenv

load_dotenv()

RAG_CONFIG = {
    # Azure Cognitive Search
    'search_endpoint': os.getenv('AZURE_SEARCH_ENDPOINT'),
    'search_key': os.getenv('AZURE_SEARCH_KEY'),
    'index_name': 'enterprise-rag-index',
    
    # Azure OpenAI
    'openai_endpoint': os.getenv('AZURE_OPENAI_ENDPOINT'),
    'openai_key': os.getenv('AZURE_OPENAI_KEY'),
    'api_version': os.getenv('AZURE_OPENAI_API_VERSION', '2024-02-15-preview'),
    'deployment_name': 'gpt-4',
    'embedding_deployment': 'text-embedding-3-small',
    
    # SharePoint
    'sharepoint_config': {
        'site_url': os.getenv('SHAREPOINT_SITE_URL'),
        'username': os.getenv('SHAREPOINT_USERNAME'),
        'password': os.getenv('SHAREPOINT_PASSWORD'),
        'library_name': 'Documents'
    },
    
    # Exchange
    'exchange_config': {
        'username': os.getenv('EXCHANGE_USERNAME'),
        'password': os.getenv('EXCHANGE_PASSWORD'),
        'email': os.getenv('EXCHANGE_EMAIL'),
        'keywords': ['project', 'approval', 'deliverable', 'urgent']
    },
    
    # QA Database
    'qa_connection_string': os.getenv('QA_DB_CONNECTION_STRING'),
    
    # Application
    'log_level': os.getenv('LOG_LEVEL', 'INFO'),
    'environment': os.getenv('ENVIRONMENT', 'development')
}