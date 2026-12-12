import unittest
import pandas as pd
from main import match
class MatchingTests(unittest.TestCase):
    def test_variants(self):
        titles=['Nexa P8 8GB 256GB Black Smartphone','Black Nexa P8 8GB/256GB Smartphoen','Nexa P8 Pro 8GB 256GB Black Smartphone','Nexa P8 8GB 256GB Black Smartphone Pack of 2']
        df=pd.DataFrame({'title':titles,'details':['']*4,'brand':['Nexa']*4,'category':['Mobiles']*4})
        ids=match(df).group_id.tolist()
        self.assertEqual(ids[0],ids[1]); self.assertEqual(len(set(ids)),3)
if __name__=='__main__': unittest.main()
