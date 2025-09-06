import unittest
import os
from unittest.mock import patch, MagicMock
from agno.storage.sqlite import SqliteStorage
from agno.memory.v2.db.sqlite import SqliteMemoryDb
from agno.vectordb.lancedb import LanceDb

class TestPersistence(unittest.TestCase):

    def setUp(self):
        self.user_id = "test_persistence_user"
        self.db_path = f"{self.user_id}.db"
        self.vector_db_path = f"data/lancedb/{self.user_id}"

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        if os.path.exists(self.vector_db_path):
            import shutil
            shutil.rmtree(self.vector_db_path)

    def test_session_storage(self):
        storage = SqliteStorage(db_file=self.db_path)
        session_id = "test_session"
        storage.save_session(session_id, {"key": "value"})
        sessions = storage.get_sessions()
        self.assertIn(session_id, [s['session_id'] for s in sessions])

    def test_user_memory(self):
        memory = SqliteMemoryDb(db_file=self.db_path)
        memory.add_memory("user", "test_user", "test_memory")
        memories = memory.get_memories("user", "test_user")
        self.assertIn("test_memory", memories)

    @patch('agno.embedder.google.GeminiEmbedder')
    def test_knowledge_base(self, MockGeminiEmbedder):
        mock_embedding_instance = MockGeminiEmbedder.return_value
        mock_embedding_instance.embed.return_value = [[0.1, 0.2, 0.3]]

        knowledge = LanceDb(table_name=self.user_id, embedder=mock_embedding_instance)
        knowledge.add("test content")
        results = knowledge.query("test query", n=1)
        self.assertEqual(len(results), 1)
        self.assertIn("test content", results[0])

if __name__ == '__main__':
    unittest.main()
