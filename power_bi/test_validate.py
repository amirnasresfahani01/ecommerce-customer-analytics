"""Synthetic-only regression tests for export validator."""
import csv
import tempfile
import unittest
from pathlib import Path
from power_bi.validate import validate

class ExportTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.write("FactSales",["source_row","customer_key","product_key","country_key","purchase_key","sale_date","quantity_units","revenue_mills"],[
            [1,"1","58","46","1:41","2024-01-03",1,1000],
            [2,"1","58","46","1:42","2024-01-05",2,2000]])
        self.write("DimCustomer",["customer_key","snapshot_date","recency_days","frequency","monetary_mills"],[["1","2024-01-06",1,2,3000]])
        self.write("DimProduct",["product_key"],[["58"]])
        self.write("DimCountry",["country_key"],[["46"]])
        self.write("FinanceReference",["sale_lines","units","accepted_sales_mills","customers","purchase_keys","repeat_customers","aov_proxy_mills","repeat_customer_pct"],[[2,3,3000,1,2,1,1500,100]])
        self.write("MonthlyReference",["month_start","accepted_sales_mills","customers","active_purchase_keys","sale_lines"],[["2024-01-01",3000,1,2,2]])
        self.write("QualityReference",["input_rows","accepted","duplicate","missing_customer","non_sale","invalid"],[[3,2,1,0,0,0]])
        self.cohort_header=["cohort_month","month_age","cohort_customers","coverage_status","active_customers","revenue_mills","retention_pct"]
        self.cells=[["2024-01-01",0,1,"boundary_month",1,3000,100]]+[["2024-01-01",i,1,"censored","","",""] for i in range(1,13)]
        self.write("CohortRetention",self.cohort_header,self.cells)

    def write(self,name,header,rows):
        with (self.root/(name+".csv")).open("w",encoding="utf-8",newline="") as stream:
            writer=csv.writer(stream)
            writer.writerow(header)
            writer.writerows(rows)

    def test_valid(self):
        self.assertEqual(validate(self.root,"synthetic")["purchase_keys"],2)

    def test_orphan(self):
        self.write("DimProduct",["product_key"],[["59"]])
        with self.assertRaisesRegex(ValueError,"orphan"):
            validate(self.root,"synthetic")

    def test_duplicate_dimension(self):
        self.write("DimCountry",["country_key"],[["46"],["46"]])
        with self.assertRaisesRegex(ValueError,"uniqueness"):
            validate(self.root,"synthetic")

    def test_monthly_drift(self):
        self.write("MonthlyReference",["month_start","accepted_sales_mills","customers","active_purchase_keys","sale_lines"],[["2024-01-01",3001,1,2,2]])
        with self.assertRaisesRegex(ValueError,"monthly"):
            validate(self.root,"synthetic")

    def test_censored_not_zero(self):
        self.cells[1][-1]=0
        self.write("CohortRetention",self.cohort_header,self.cells)
        with self.assertRaisesRegex(ValueError,"censored"):
            validate(self.root,"synthetic")

    def test_incomplete_grid(self):
        self.write("CohortRetention",self.cohort_header,self.cells[:-1])
        with self.assertRaisesRegex(ValueError,"grid"):
            validate(self.root,"synthetic")

    def test_wrong_scope(self):
        with self.assertRaisesRegex(ValueError,"scope"):
            validate(self.root,"unknown")

if __name__=="__main__":
    unittest.main()
