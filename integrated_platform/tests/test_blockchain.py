import unittest

from integrated_platform.blockchain.blockchain import Blockchain
from integrated_platform.blockchain.transaction import Transaction


class TestBlockchain(unittest.TestCase):
    def test_add_and_mine(self) -> None:
        chain = Blockchain(max_transactions_per_block=2)
        tx1 = Transaction("test", {"value": 1}, "user")
        tx2 = Transaction("test", {"value": 2}, "user")
        chain.add_transaction(tx1)
        chain.add_transaction(tx2)
        # Two transactions should trigger a new block, so chain length is 2
        self.assertEqual(len(chain.chain), 2)
        # Validate chain integrity
        self.assertTrue(chain.is_chain_valid())


if __name__ == "__main__":
    unittest.main()