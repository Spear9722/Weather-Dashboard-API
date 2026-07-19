from enum import Enum


class HistoricalPeriod(str, Enum):
    DECADE = "decade"
    FIVE_YEARS = "5_years"
    YEAR = "year"
    SIX_MONTHS = "6_months"
    THREE_MONTHS = "3_months"
    MONTH = "month"
    TWO_WEEKS = "2_weeks"
    TEN_DAYS = "10_days"
    WEEK = "week"