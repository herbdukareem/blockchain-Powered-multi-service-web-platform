import os
import tempfile
import unittest

from integrated_platform.blockchain.blockchain import Blockchain
from integrated_platform.blockchain.smart_contracts.file_sharing import FileSharingContract


class TestFileSharing(unittest.TestCase):
    def test_upload_and_access(self) -> None:
        blockchain = Blockchain(max_transactions_per_block=5)
        contract = FileSharingContract(blockchain)
        # Create a temporary file
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp.write(b"hello world")
            tmp_path = tmp.name
        try:
            file_id = contract.upload_file(tmp_path, owner="alice", permitted_users=[])
            # Owner should have access
            self.assertTrue(contract.has_access(file_id, "alice"))
            # Another user should not have access until granted
            self.assertFalse(contract.has_access(file_id, "bob"))
            # Grant access and test again
            contract.grant_access(file_id, user="bob", granter="alice")
            self.assertTrue(contract.has_access(file_id, "bob"))
        finally:
            os.remove(tmp_path)


if __name__ == "__main__":
    unittest.main()