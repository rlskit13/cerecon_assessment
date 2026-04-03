# Enterprise RAG System

A secure, scalable Retrieval-Augmented Generation (RAG) system for enterprise Azure environments. Indexes SharePoint documents, project emails, and QA records with semantic search and automatic citation generation.

## Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Data Sources                              │
├──────────────────┬──────────────────┬──────────────────────┤
│   SharePoint     │   Exchange/      │   QA Database/       │
│   Documents      │   Outlook        │   JSON Files         │
└────────┬─────────┴────────┬─────────┴──────────┬────────────┘
         │                  │                    │
         └──────────────────┼────────────────────┘
                            │
                    ┌───────▼───────┐
                    │   Indexing    │
                    │   Pipeline    │
                    └───────┬───────┘
                            │
          ┌─────────────────┼─────────────────┐
          │                 │                 │
    ┌─────▼────┐    ┌──────▼──────┐   ┌─────▼─────┐
    │ Document │    │  Embeddings │   │  Vector   │
    │ Processing   │  (Azure      │   │  Store    │
    │          │    │   OpenAI)   │   │ (Cognitive│
    └─────┬────┘    └──────┬──────┘   │  Search)  │
          │                 │          └─────▲─────┘
          └─────────────────┼────────────────┘
                            │
                    ┌───────▼────────┐
                    │  Semantic      │
                    │  Search &      │
                    │  LLM Response  │
                    │  Generation    │
                    └───────┬────────┘
                            │
                    ┌───────▼──────────┐
                    │ Answer with      │
                    │ Citations &      │
                    │ Source Links     │
                    └──────────────────┘
```

### Key Components

1. **Data Ingestion Layer**: Connects to multiple enterprise sources
   - SharePoint Lists/Libraries (via office365-rest-python-client)
   - Exchange/Outlook emails (via office365-rest-python-client)
   - SQL databases and JSON files

2. **Processing Layer**: Extracts and prepares documents
   - Content normalization
   - Metadata extraction
   - Document chunking

3. **Embedding Layer**: Converts text to vectors
   - Azure OpenAI embeddings
   - Semantic understanding
   - Vector storage in Azure Cognitive Search

4. **Retrieval Layer**: Finds relevant documents
   - Hybrid search (BM25 + semantic)
   - Top-K document retrieval
   - Relevance scoring

5. **Generation Layer**: Creates cited responses
   - LLM-based answer synthesis
   - Citation tracking
   - Source linking

## Features

✅ **Secure Authentication**
- Azure Managed Identity (DefaultAzureCredential)
- No credentials stored in code
- Enterprise-grade security

✅ **Multi-Source Integration**
- SharePoint document libraries
- Exchange/Outlook email ingestion (Office365 Graph API)
- SQL database QA records
- JSON file support

✅ **Semantic Search**
- Vector embeddings for accurate matching
- Hybrid search capabilities
- Relevance scoring

✅ **Citation Management**
- Automatic source tracking
- Document path references
- Relevance scores
- Creation date metadata

✅ **Scalability**
- Azure Cognitive Search indexing
- Batch processing support
- Incremental updates

## Recent Updates

### Version 1.1 - Dependency Fixes & Library Updates

**Changes Made:**

1. **Fixed Dependency Conflicts**
   - Updated `openai==1.3.0` → `openai>=1.6.1,<2.0.0` for compatibility with langchain-openai
   - Removed unavailable `exchangelib` package (v4.14.0 doesn't exist on PyPI)

2. **Email Integration Update**
   - Replaced `exchangelib` with `office365-rest-python-client`
   - Now uses Microsoft Graph API for email processing
   - Better compatibility with Azure AD authentication

3. **Enhanced RAG System**
   - Improved error handling throughout all methods
   - Added proper logging for debugging
   - Better document indexing with metadata preservation
   - Complete implementation of SharePoint library processing
   - Full SQL database integration for QA records

4. **Updated Requirements**
   - Removed: `exchangelib==4.14.0`
   - Added: office365-rest-python-client (included in dependencies)
   - All versions now verified and compatible

## Prerequisites

- **Azure Resources**:
  - Azure Cognitive Search instance
  - Azure OpenAI instance (GPT-4 deployment)
  - Text-embedding-3-small deployment
  - Azure Storage Account (optional)

- **Python**: 3.9 or higher

- **Azure CLI**: Installed and authenticated
  ```bash
  az login
  ```

- **Enterprise Access**:
  - SharePoint site access
  - Exchange/Outlook mailbox access
  - QA database credentials

## Installation

### 1. Clone or Navigate to Repository

```bash
cd c:\Users\losk_\Downloads\cerecon\cerecon_assessment
```

### 2. Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Azure Resources

#### Create Azure Cognitive Search Index

```bash
az search service create \
  --name cerecon-search \
  --resource-group your-resource-group \
  --sku standard
```

#### Get Azure OpenAI Keys

```bash
az cognitiveservices account keys list \
  --name your-openai-instance \
  --resource-group your-resource-group
```

### 5. Setup Environment Variables

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env` with your Azure credentials:

```
# Azure Cognitive Search
AZURE_SEARCH_ENDPOINT=https://cerecon-search.search.windows.net
AZURE_SEARCH_KEY=your-search-key

# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://your-instance.openai.azure.com/
AZURE_OPENAI_KEY=your-openai-key
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# SharePoint
SHAREPOINT_SITE_URL=https://yourcompany.sharepoint.com/sites/YourSite
SHAREPOINT_USERNAME=your.email@company.com
SHAREPOINT_PASSWORD=your-app-password

# Exchange
EXCHANGE_USERNAME=your.email@company.com
EXCHANGE_PASSWORD=your-app-password
EXCHANGE_EMAIL=your.email@company.com

# QA Database
QA_DB_CONNECTION_STRING=Driver={ODBC Driver 17 for SQL Server};Server=your-server;Database=qa_db;UID=your-user;PWD=your-password
```

### 6. Initialize Search Index

```bash
python setup_index.py
```

## Usage

### Basic Query with Citations

```python
from rag_system import EnterpriseRAGSystem
from config import RAG_CONFIG

# Initialize
rag = EnterpriseRAGSystem(RAG_CONFIG)

# Query
query = "What is the project timeline for Q2 2026?"
answer, citations = rag.semantic_search_with_citations(query, top_k=5)

print(f"Answer: {answer}")
for citation in citations:
    print(f"  {citation['id']} {citation['source']} - Path: {citation['path']}")
```

### Index Data Sources

```python
from rag_system import EnterpriseRAGSystem
from config import RAG_CONFIG

rag = EnterpriseRAGSystem(RAG_CONFIG)

# Index SharePoint
rag.index_sharepoint_documents(RAG_CONFIG['sharepoint_config'])

# Index Emails
rag.index_project_emails(RAG_CONFIG['exchange_config'])

# Index QA Records
rag.index_qa_records(RAG_CONFIG['qa_connection_string'])
```

### Run Full Pipeline

```bash
python main.py
```

## Configuration Details

### SharePoint Configuration
- Connects via office365-rest-python-client
- Supports document libraries and lists
- Automatic metadata extraction
- Recursive folder processing
- Incremental indexing support

### Exchange Configuration (Office365 Graph API)
- Uses Microsoft Graph API via office365-rest-python-client
- Filters by keywords (customizable)
- Extracts subject and body
- Preserves sender information
- Better Azure AD integration

### QA Database Configuration
- Supports SQL Server and MySQL
- Stores question-answer pairs
- Tracks creation dates
- Enables versioning
- Batch processing for large datasets

## API Reference

### EnterpriseRAGSystem

#### `__init__(config: dict)`
Initialize the RAG system with Azure credentials and endpoints.

#### `semantic_search_with_citations(query: str, top_k: int = 5) -> Tuple[str, List[dict]]`
Performs semantic search and returns an answer with citations.

**Parameters:**
- `query`: Search query string
- `top_k`: Number of top results to retrieve (default: 5)

**Returns:**
- `answer`: Generated response with citations
- `citations`: List of citation dictionaries with source information

#### `index_sharepoint_documents(sharepoint_config: dict) -> None`
Index all documents from SharePoint library.

#### `index_project_emails(exchange_config: dict) -> None`
Index emails from Exchange matching keywords (using Office365 Graph API).

#### `index_qa_records(qa_source: str) -> None`
Index QA records from JSON file or database.

#### `_index_document(document: dict) -> None`
Internal method to index a single document with metadata.

#### `_process_sharepoint_library(ctx, library_name: str) -> None`
Internal method to process all documents in a SharePoint library.

#### `_index_from_database(connection_string: str) -> None`
Internal method to index QA records from SQL database.

## Security Best Practices

✅ **Credential Management**
- Use Azure Key Vault for production
- Never commit `.env` file (use .gitignore)
- Rotate credentials regularly
- Use service principals for automation

✅ **Access Control**
- Implement Azure RBAC policies
- Restrict SharePoint/Exchange access
- Audit database queries
- Monitor search index access

✅ **Data Protection**
- Enable encryption at rest
- Use HTTPS for all connections
- Implement data retention policies
- GDPR compliance for personal data

## Troubleshooting

### Authentication Errors
```
Issue: "DefaultAzureCredential could not find credentials"
Solution: Run `az login` and ensure subscription is set
```

### Dependency Installation Failed
```
Issue: "No matching version found for exchangelib==4.13.0"
Solution: Use requirements.txt without exchangelib, use office365-rest-python-client instead
```

### Search Index Not Found
```
Issue: "Index not found" error
Solution: Run `python setup_index.py` to create index
```

### Email Indexing Failures
```
Issue: "Graph API connection failed"
Solution: Verify EXCHANGE credentials in .env, check Office365 permissions
```

### SharePoint Access Denied
```
Issue: "Access denied" error
Solution: Ensure user has read access to SharePoint library, verify site URL
```

## Performance Optimization

- **Batch Processing**: Index in batches of 500-1000 documents
- **Caching**: Cache embeddings for repeated queries
- **Index Tuning**: Adjust Azure Search partition/replica count
- **Query Optimization**: Use filters to reduce search scope

## Monitoring & Logging

Enable logging for debugging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Monitor Azure resources:
- Azure Portal: Search Service metrics
- Application Insights: LLM response times
- Azure Monitor: Overall system health

## File Structure

```
cerecon_assessment/
├── README.md              # This file
├── requirements.txt       # Python dependencies
├── config.py             # Configuration management
├── rag_system.py         # Core RAG system implementation
├── main.py               # Application entry point
├── setup_index.py        # Search index initialization
├── .env.example          # Environment variables template
├── .env                  # Environment variables (not in git)
├── .gitignore            # Git ignore rules
└── tests/
    └── test_rag_system.py # Unit tests (optional)
```

## Contributing

1. Create feature branch: `git checkout -b feature/your-feature`
2. Commit changes: `git commit -am 'Add feature'`
3. Push to branch: `git push origin feature/your-feature`
4. Submit pull request

## Version History

- **v1.1** (Current) - Dependency fixes and office365-rest-python-client integration
- **v1.0** - Initial release with multi-source RAG system

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
- Check troubleshooting section
- Review Azure documentation
- Review office365-rest-python-client documentation
- Contact enterprise support team