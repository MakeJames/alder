"""Test the methods of the utility module."""

import pytest

from alder.utils import empty_string_to_none, normalise_string


class TestEmptyStringToNone:
    """Test the empty_string_to_none utility function."""

    @pytest.mark.parametrize(
        ("input_value", "expected_output"),
        [
            pytest.param(
                "",
                None,
                id="empty string",
            ),
            pytest.param(
                "non-empty string",
                "non-empty string",
                id="non-empty string",
            ),
            pytest.param(
                None,
                None,
                id="None value",
            ),
            pytest.param(
                "   " * 1000,
                None,
                id="string with only spaces",
            ),
            pytest.param(
                "\t\t\t",
                None,
                id="string with only tabs",
            ),
            pytest.param(
                "\n\n\n",
                None,
                id="string with only newlines",
            ),
            pytest.param(
                "\r\r\r",
                None,
                id="string with only carriage returns",
            ),
            pytest.param(
                "\u200b\u200b\u200b",
                None,
                id="string with only zero-width spaces",
            ),
            pytest.param(
                "\ufeff\ufeff\ufeff",
                None,
                id="string with only zero-width no-break spaces",
            ),
            pytest.param(
                " \t\n\r\u200b\ufeff",
                None,
                id="string with mixed whitespace characters",
            ),
            pytest.param(
                "non-empty string with whitespace",
                "non-empty string with whitespace",
                id="non-empty string with whitespace",
            ),
            pytest.param(
                "non-empty string with zero-width space\u200b",
                "non-empty string with zero-width space\u200b",
                id="non-empty string with zero-width space",
            ),
            pytest.param(
                " " * 9_999 + "a",
                " " * 9_999 + "a",
                id="string with many spaces followed by a character",
            ),
            pytest.param(
                "\t\r\n\u200b\ufeff" * 10_000,
                None,
                id="string with many tabs followed by a character",
            ),
        ],
    )
    def test_empty_string_to_none(
        self, input_value: str | None, expected_output: str | None
    ) -> None:
        """R-BICEP: Right."""
        assert empty_string_to_none(input_value) == expected_output


class TestNormaliseString:
    """Test the normalise_string utility function."""

    @pytest.mark.parametrize(
        ("input_value", "expected_output"),
        [
            pytest.param(
                "",
                None,
                id="empty string",
            ),
            pytest.param(
                "non-empty string",
                "non-empty string",
                id="non-empty string",
            ),
            pytest.param(
                None,
                None,
                id="None value",
            ),
            pytest.param(
                "   " * 1000,
                None,
                id="string with only spaces",
            ),
            pytest.param(
                "\t\t\t",
                None,
                id="string with only tabs",
            ),
            pytest.param(
                "\n\n\n",
                None,
                id="string with only newlines",
            ),
            pytest.param(
                "\r\r\r",
                None,
                id="string with only carriage returns",
            ),
            pytest.param(
                "\u200b\u200b\u200b",
                None,
                id="string with only zero-width spaces",
            ),
            pytest.param(
                "\ufeff\ufeff\ufeff",
                None,
                id="string with only zero-width no-break spaces",
            ),
            pytest.param(
                " \t\n\rleading whitespace",
                "leading whitespace",
                id="string with leading whitespace",
            ),
            pytest.param(
                "trailing whitespace \t\n\r",
                "trailing whitespace",
                id="string with trailing whitespace",
            ),
            pytest.param(
                "null",
                None,
                id="string with 'null' literal",
            ),
            pytest.param(
                "None",
                None,
                id="string with 'None' literal",
            ),
            pytest.param(
                "nil",
                None,
                id="string with 'nil' literal",
            ),
            pytest.param(
                "n/a",
                None,
                id="string with 'n/a' literal",
            ),
            pytest.param(
                "na",
                None,
                id="string with 'na' literal",
            ),
            pytest.param(
                "nan",
                "nan",
                id="string with 'nan' literal",
            ),
            pytest.param(
                "undefined",
                None,
                id="string with 'undefined' literal",
            ),
            pytest.param(
                "😀",
                "😀",
                id="string with emoji",
            ),
            pytest.param(
                "©",
                "©",
                id="string with copyright symbol",
            ),
            pytest.param(
                "™",
                "™",
                id="string with trademark symbol",
            ),
        ],
    )
    def test_normalise_string(
        self, input_value: str | None, expected_output: str | None
    ) -> None:
        """R-BICEP: Right."""
        assert normalise_string(input_value) == expected_output
