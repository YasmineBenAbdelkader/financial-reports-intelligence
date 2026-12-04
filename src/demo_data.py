
import pandas as pd


def get_financial_data() -> pd.DataFrame:
    """
    Return illustrative annual financial data.

    Monetary values are expressed in EUR millions.
    These figures are synthetic and are not extracted
    from real financial reports.
    """

    return pd.DataFrame({
        "Year": ["2022", "2023", "2024", "2025"],

        "Revenue": [7.2, 8.5, 10.1, 12.5],

        "Expenses": [5.8, 6.4, 7.5, 8.9],

        "Net Income": [1.4, 2.1, 2.6, 3.6],

        "Total Assets": [21.5, 24.2, 28.5, 30.8],

        "Total Liabilities": [13.2, 14.8, 17.5, 18.4]
    })


def get_expense_data() -> pd.DataFrame:
    """
    Return illustrative operating expense composition.
    Percentages sum to 100.
    """

    return pd.DataFrame({
        "Category": [
            "Personnel",
            "Operations",
            "Administration",
            "Depreciation",
            "Other"
        ],

        "Amount": [42, 28, 14, 10, 6]
    })


def get_demo_reports() -> pd.DataFrame:
    """
    Return illustrative financial report metadata.
    """

    return pd.DataFrame({
        "Document": [
            "Annual_Report_2025.pdf",
            "Annual_Report_2024.pdf",
            "Financial_Statement_2023.pdf",
            "Annual_Report_2022.pdf"
        ],

        "Reporting Period": [
            "2025",
            "2024",
            "2023",
            "2022"
        ],

        "Pages": [42, 38, 31, 29],

        "Document Type": [
            "Annual Report",
            "Annual Report",
            "Financial Statement",
            "Annual Report"
        ],

        "Status": [
            "Demo",
            "Demo",
            "Demo",
            "Demo"
        ]
    })
