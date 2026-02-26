import unittest
from unittest.mock import patch, MagicMock

from chatbot import api_calling, load_document_context, read_uploaded_file

class TestStreamlitChatbot(unittest.TestCase):

    @patch('chatbot.st.session_state', new_callable=lambda: {'user_input': [], 'openai_response': []})
    @patch('chatbot.client.chat.completions.create')
    def test_api_calling(self, mock_create, mock_session_state):
        # Mock the response from the OpenAI API
        mock_create.return_value = MagicMock(choices=[MagicMock(message=MagicMock(content="Test Response"))])
        
        # Test api_calling function
        response = api_calling("Hello", [{"role": "user", "content": "Hi"}])
        self.assertEqual(response, "Test Response")

    @patch('builtins.open', new_callable=unittest.mock.mock_open, read_data="line1\nline2\nline3")
    def test_load_document_context_success(self, mock_file):
        # Test loading a file with fewer than 10 lines
        response = load_document_context('dummy_path.txt')
        self.assertEqual(response[0]['role'], 'system')
        self.assertIn('line1\nline2\nline3', response[0]['content'])

    @patch('builtins.open', new_callable=unittest.mock.mock_open, read_data="line1\nline2\nline3\nline4\nline5\nline6\nline7\nline8\nline9\nline10\nline11")
    def test_load_document_context_fail(self, mock_file):
        # Test loading a file with more than 10 lines
        response = load_document_context('dummy_path.txt')
        self.assertIsNone(response[0]['content'])
        self.assertEqual(response[0]['error'], 'The file has more than 10 lines.')

    def test_read_uploaded_file(self):
        # Create a mock for the uploaded file
        class MockUploadFile:
            def getvalue(self):
                return b"line1\nline2\nline3"
        
        uploaded_file = MockUploadFile()
        response = read_uploaded_file(uploaded_file)
        self.assertIn('line3', response[0]['content'])

    @patch('builtins.open', side_effect=FileNotFoundError())
    def test_load_document_context_file_not_found(self, mock_open):
        # Test file not found exception
        response = load_document_context('nonexistent_file.txt')
        self.assertEqual(response[0]['error'], "File not found.")

if _name_ == '_main_':
    unittest.main()