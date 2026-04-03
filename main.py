import logging
from rag_system import EnterpriseRAGSystem
from config import RAG_CONFIG

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main application entry point"""
    try:
        logger.info("🚀 Starting Enterprise RAG System")
        
        rag = EnterpriseRAGSystem(RAG_CONFIG)
        
        # Example queries
        queries = [
            "What is the project timeline for Q2 2026?",
            "Who are the project stakeholders?",
            "What are the deliverables?"
        ]
        
        for query in queries:
            logger.info(f"\n📋 Processing query: {query}")
            answer, citations = rag.semantic_search_with_citations(query, top_k=3)
            
            print(f"\n{'='*60}")
            print(f"Query: {query}")
            print(f"{'='*60}")
            print(f"Answer:\n{answer}\n")
            print(f"Citations:")
            for citation in citations:
                print(f"  {citation['id']} {citation['source']}")
                if citation['path']:
                    print(f"      Path: {citation['path']}")
            print(f"{'='*60}\n")
        
        logger.info("✓ Enterprise RAG System completed successfully")
        
    except Exception as e:
        logger.error(f"Application error: {str(e)}")
        raise

if __name__ == "__main__":
    main()