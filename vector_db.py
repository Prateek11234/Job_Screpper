import chromadb
from chromadb.config import Settings
import json
import os
import shutil
from typing import List, Dict
import uuid
from datetime import datetime

class JobVectorDB:
    """Vector database for storing and searching jobs"""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        """Initialize ChromaDB client"""
        self.persist_directory = persist_directory
        
        # Try to initialize, if schema error occurs, delete old DB and recreate
        try:
            self.client = chromadb.PersistentClient(
                path=persist_directory,
                settings=Settings(anonymized_telemetry=False)
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="jobs",
                metadata={"description": "Job listings from various portals"}
            )
        except Exception as e:
            # If schema error, delete old database and recreate
            if "no such column" in str(e) or "OperationalError" in str(e):
                print(f"Database schema mismatch detected. Recreating database...")
                self._recreate_database()
            else:
                raise
    
    def _recreate_database(self):
        """Delete old database and create a new one"""
        try:
            # Close client if exists
            if hasattr(self, 'client') and self.client:
                try:
                    self.client = None
                except:
                    pass
            
            # Delete old database directory
            if os.path.exists(self.persist_directory):
                shutil.rmtree(self.persist_directory)
                print(f"Deleted old database directory: {self.persist_directory}")
            
            # Create new database
            self.client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=Settings(anonymized_telemetry=False)
            )
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name="jobs",
                metadata={"description": "Job listings from various portals"}
            )
            print("Database recreated successfully")
        except Exception as e:
            print(f"Error recreating database: {e}")
            raise
    
    def add_jobs(self, jobs: List[Dict]) -> None:
        """Add jobs to the vector database"""
        if not jobs:
            return
        
        # Prepare data for ChromaDB
        ids = []
        documents = []
        metadatas = []
        
        for job in jobs:
            # Generate unique ID
            job_id = str(uuid.uuid4())
            ids.append(job_id)
            
            # Create document text for embedding
            doc_text = f"{job.get('title', '')} {job.get('company', '')} {job.get('description', '')} {job.get('location', '')}"
            documents.append(doc_text)
            
            # Store metadata
            metadata = {
                'title': job.get('title', ''),
                'company': job.get('company', ''),
                'location': job.get('location', ''),
                'salary': job.get('salary', ''),
                'experience': job.get('experience', ''),
                'description': job.get('description', ''),
                'link': job.get('link', ''),
                'source': job.get('source', ''),
                'scraped_at': job.get('scraped_at', datetime.now().isoformat())
            }
            metadatas.append(metadata)
        
        # Add to collection
        try:
            self.collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas
            )
            print(f"Added {len(jobs)} jobs to vector database")
        except Exception as e:
            print(f"Error adding jobs to vector DB: {e}")
    
    def search_jobs(self, query: str, n_results: int = 10) -> List[Dict]:
        """Search for jobs using semantic search"""
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            jobs = []
            if results['metadatas'] and len(results['metadatas']) > 0:
                for metadata_list in results['metadatas']:
                    for metadata in metadata_list:
                        jobs.append(metadata)
            
            return jobs
        except Exception as e:
            print(f"Error searching jobs: {e}")
            return []
    
    def get_all_jobs(self, limit: int = 100) -> List[Dict]:
        """Get all jobs from the database"""
        try:
            results = self.collection.get(limit=limit)
            
            jobs = []
            if results['metadatas']:
                for metadata in results['metadatas']:
                    jobs.append(metadata)
            
            return jobs
        except Exception as e:
            print(f"Error getting all jobs: {e}")
            return []
    
    def clear_database(self) -> None:
        """Clear all jobs from the database"""
        try:
            self.client.delete_collection(name="jobs")
            self.collection = self.client.get_or_create_collection(
                name="jobs",
                metadata={"description": "Job listings from various portals"}
            )
            print("Database cleared successfully")
        except Exception as e:
            print(f"Error clearing database: {e}")
    
    def get_stats(self) -> Dict:
        """Get database statistics"""
        try:
            count = self.collection.count()
            return {
                'total_jobs': count,
                'collection_name': 'jobs'
            }
        except Exception as e:
            print(f"Error getting stats: {e}")
            return {'total_jobs': 0, 'collection_name': 'jobs'}

