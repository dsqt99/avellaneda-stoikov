import unittest
from strategy import AvellanedaStoikovStrategy

class TestStrategy(unittest.TestCase):
    def setUp(self):
        # Parameters from the paper/simulation default
        self.strategy = AvellanedaStoikovStrategy(
            gamma=0.1,
            sigma=2.0,
            k=1.5,
            T=1.0,
            dt=0.005
        )

    def test_reservation_price_neutral(self):
        """Test reservation price with 0 inventory."""
        mid_price = 100.0
        inventory = 0
        
        bid, ask, res_price, spread = self.strategy.calculate_quotes(mid_price, inventory)
        
        # When q=0, reservation price should equal mid price
        self.assertAlmostEqual(res_price, mid_price)
        # Bid and Ask should be symmetric around mid
        self.assertAlmostEqual(ask - mid_price, mid_price - bid)

    def test_reservation_price_long(self):
        """Test reservation price with positive inventory (Long)."""
        mid_price = 100.0
        inventory = 5 # Holding 5 units
        
        bid, ask, res_price, spread = self.strategy.calculate_quotes(mid_price, inventory)
        
        # Reservation price should be LOWER than mid price to encourage selling
        self.assertLess(res_price, mid_price)
        # Optimal Ask should be lower than neutral case (to sell faster)
        # Optimal Bid should be lower than neutral case (to buy less likely)

    def test_reservation_price_short(self):
        """Test reservation price with negative inventory (Short)."""
        mid_price = 100.0
        inventory = -5 # Short 5 units
        
        bid, ask, res_price, spread = self.strategy.calculate_quotes(mid_price, inventory)
        
        # Reservation price should be HIGHER than mid price to encourage buying
        self.assertGreater(res_price, mid_price)

if __name__ == '__main__':
    unittest.main()
