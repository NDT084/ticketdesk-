import unittest 
from app.tickets import niveau_priorite 
class TestPriorite(unittest.TestCase): 
    def test_haute(self): 
        self.assertEqual(niveau_priorite("haute"), 3) 
    def test_casse_et_espaces(self): 
        self.assertEqual(niveau_priorite("  Normale "), 2) 
    def test_inconnue(self): 
        with self.assertRaises(ValueError): 
            niveau_priorite("urgente") 
if __name__ == "__main__": 
    unittest.main()