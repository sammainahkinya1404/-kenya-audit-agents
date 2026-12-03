import unittest

from audit.parse import parse_pages

PAGE1 = """
COUNTY EXECUTIVE OF MURANG'A - NO.21
REPORT ON THE FINANCIAL STATEMENTS
Basis for Qualified Opinion
637. Undisclosed Decrease in Retention Money
The statement of cash flows reflects Nil balance. Note 18 reflects a decrease of
Kshs.104,985,718 not disclosed.
638.
Irregularities in the Use of Goods and
Services
638.1 Unsupported Training Expenses
An amount of Kshs.93,316,938 was not supported.
638.1.1 Engagement of Excess Advisors
Three advisors were engaged.
1. this numbered list item is not a heading
326
"""
PAGE2 = """
327
continued text on the next page.
30 June, 2024. A line starting with a date is not a heading
REPORT ON LAWFULNESS AND EFFECTIVENESS IN THE USE OF PUBLIC
Basis for Conclusion
639. Delay in Implementation of Projects
2020. The year in a sentence must not become a heading
"""


class ParseTest(unittest.TestCase):
    def setUp(self):
        self.f = parse_pages([PAGE1, PAGE2], source="t.pdf")

    def test_paragraphs_and_titles(self):
        self.assertEqual([r["para"] for r in self.f], ["637", "638", "638.1", "638.1.1", "639"])
        self.assertEqual(self.f[3]["parent"], "638.1")
        self.assertEqual(self.f[1]["title"], "Irregularities in the Use of Goods and Services")
        self.assertEqual(self.f[2]["parent"], "638")

    def test_entity_and_sections(self):
        r = self.f[0]
        self.assertEqual((r["entity"], r["entity_type"], r["county_no"]), ("Murang'a", "executive", 21))
        self.assertEqual((r["part"], r["subsection"]), ("financial_statements", "Basis for Qualified Opinion"))
        self.assertEqual(self.f[4]["part"], "lawfulness")

    def test_amounts_pages_and_noise(self):
        self.assertEqual(self.f[0]["amounts_kshs"], [104985718.0])
        self.assertEqual(self.f[3]["pages"], [1, 2])
        self.assertIn("list item", self.f[3]["text"])
        self.assertNotIn("326", self.f[3]["text"])
        self.assertIn("30 June, 2024. A line", self.f[3]["text"])
        self.assertIn("2020. The year", self.f[4]["text"])


class BoldTitleTest(unittest.TestCase):
    """With the PDF's bold flags, a wrapped title is joined even when it doesn't end mid-phrase,
    and a bold table header right after it is not."""

    def test_wrapped_title_and_table_header(self):
        page = [("COUNTY EXECUTIVE OF NANDI - NO.29", True), ("REPORT ON LAWFULNESS AND EFFECTIVENESS IN USE OF PUBLIC", True),
                ("581. Failure to Remit National Industrial Training Authority (NITA) Training", True), ("Levy", True),
                ("Included in the expenditure is Kshs.12,146,367.", False),
                ("582. Variances between the Statement of Cashflows and IFMIS Reports", True), ("Item", True),
                ("Cash (Kshs)", True), ("1,000", False)]
        f = parse_pages([page])
        self.assertEqual(f[0]["title"], "Failure to Remit National Industrial Training Authority (NITA) Training Levy")
        self.assertTrue(f[0]["text"].startswith("Included"))
        self.assertEqual(f[1]["title"], "Variances between the Statement of Cashflows and IFMIS Reports")
        self.assertTrue(f[1]["text"].startswith("Item"))


class VariantsTest(unittest.TestCase):
    def test_typos_and_split_headings(self):
        page = """COUNTY ASSEMBLY OF SAMBURU - NO.25
REPRORT ON THE FINANCIAL STATEMENTS
1. Unsupported Expenditure
Text.
REPORT ON LAWFULESS AND EFFECTIVENESS IN USE OF PUBLIC RESOURCES
Basis of Conclusion
2. Lack of an Audit Committee
Text mentioning the
Report on Effectiveness of Internal Control, Risk Management and Governance in a sentence.
REPORT
ON
EFFECTIVENESS
OF
INTERNAL
CONTROLS, RISK
MANAGEMENT AND GOVERNANCE
Basis for Conclusion
3. Understaffing of Internal Audit
Text."""
        f = parse_pages([page])
        self.assertEqual([r["part"] for r in f], ["financial_statements", "lawfulness", "internal_controls"])
        self.assertEqual(f[1]["subsection"], "Basis of Conclusion")
        self.assertIn("in a sentence", f[1]["text"])
        self.assertEqual(f[1]["entity_type"], "assembly")


if __name__ == "__main__":
    unittest.main()
