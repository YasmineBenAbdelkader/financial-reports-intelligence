
import pytest

from src.schemas.financial_schema import FinancialRecord
from src.analysis.anomaly_detection import FinancialAnomalyDetector


def test_detect_decrease_anomaly():
    record = FinancialRecord(
        label="Total revenue",
        values={2024: 520000, 2025: 300000},
        page_number=1,
    )

    detector = FinancialAnomalyDetector([record])

    anomalies = detector.detect_record_anomalies(record)

    assert len(anomalies) == 1
    assert anomalies[0]["direction"] == "decrease"
    assert anomalies[0]["percentage_change"] == -42.3077


def test_detect_increase_anomaly():
    record = FinancialRecord(
        label="Total revenue",
        values={2024: 100000, 2025: 150000},
        page_number=1,
    )

    detector = FinancialAnomalyDetector([record])

    anomalies = detector.detect_record_anomalies(record)

    assert len(anomalies) == 1
    assert anomalies[0]["direction"] == "increase"
    assert anomalies[0]["percentage_change"] == 50.0


def test_no_anomaly_below_threshold():
    record = FinancialRecord(
        label="Total revenue",
        values={2024: 100000, 2025: 115000},
        page_number=1,
    )

    detector = FinancialAnomalyDetector([record])

    anomalies = detector.detect_record_anomalies(record)

    assert anomalies == []


def test_custom_threshold():
    record = FinancialRecord(
        label="Total revenue",
        values={2024: 100000, 2025: 120000},
        page_number=1,
    )

    detector = FinancialAnomalyDetector(
        [record],
        threshold=15.0,
    )

    anomalies = detector.detect_record_anomalies(record)

    assert len(anomalies) == 1
    assert anomalies[0]["percentage_change"] == 20.0


def test_zero_previous_value():
    record = FinancialRecord(
        label="Net income",
        values={2024: 0, 2025: 50000},
        page_number=1,
    )

    detector = FinancialAnomalyDetector([record])

    anomalies = detector.detect_record_anomalies(record)

    assert anomalies == []


def test_insufficient_data():
    record = FinancialRecord(
        label="Total revenue",
        values={2025: 100000},
        page_number=1,
    )

    detector = FinancialAnomalyDetector([record])

    anomalies = detector.detect_record_anomalies(record)

    assert anomalies == []


def test_detect_all_records():
    records = [
        FinancialRecord(
            label="Total revenue",
            values={2024: 100000, 2025: 150000},
            page_number=1,
        ),
        FinancialRecord(
            label="Net income",
            values={2024: 50000, 2025: 48000},
            page_number=2,
        ),
        FinancialRecord(
            label="Total assets",
            values={2024: 200000, 2025: 100000},
            page_number=3,
        ),
    ]

    detector = FinancialAnomalyDetector(records)

    anomalies = detector.detect_all()

    assert len(anomalies) == 2
    assert anomalies[0]["label"] == "Total revenue"
    assert anomalies[1]["label"] == "Total assets"


def test_negative_threshold_raises_error():
    with pytest.raises(ValueError):
        FinancialAnomalyDetector([], threshold=-10)
