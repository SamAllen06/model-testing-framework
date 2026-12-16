from collections import namedtuple
from collections.abc import Mapping, Iterator

import numpy as np

from mtf.testing import ModelData


VariableDifferences = namedtuple(
    "VariableDifferences", ["indices", "ref", "test", "diff"]
)


class DifferenceStore(Mapping):
    def __init__(
            self,
            reference: ModelData,
            test: ModelData,
            ref_tolerance: float = 0.0,
            floor_tolerance: float = 0.0
    ):
        """
        Both tolerances are fractions, not percents (0.01 is 1%). See _allowed_change for
        how they combine.
        """
        self._differences = {}
        self._unchanged = []
        self._dimensions = {}
        with reference, test:
            self._find_differences(reference, test, ref_tolerance, floor_tolerance)

    def get_unchanged_variables(self) -> list[str]:
        return self._unchanged

    def get_variable_dimensions(self, variable: str) -> tuple[str, ...]:
        return self._dimensions[variable]

    def __getitem__(self, variable: str) -> VariableDifferences:
        return self._differences[variable]

    def __iter__(self) -> Iterator:
        return iter(self._differences.keys())

    def __len__(self) -> int:
        return len(self._differences)

    def _find_differences(
            self,
            reference: ModelData,
            test: ModelData,
            ref_tolerance: float,
            floor_tolerance: float
    ) -> None:
        for var in reference.keys():
            ref_data = reference[var]
            test_data = test[var]
            self._dimensions[var] = reference.get_dimensions_for_variable(var)

            # If the data is scalar, put it in a 1D array.
            if ref_data.shape == ():
                ref_data = np.array([ref_data])
                test_data = np.array([test_data])

            total_diff = test_data - ref_data
            abs_diff = np.abs(total_diff)
            allowed_change = _allowed_change(ref_data, ref_tolerance, floor_tolerance)
            indices = np.where(
                ((abs_diff > allowed_change) | np.isnan(abs_diff))
                & ~np.ma.getmaskarray(abs_diff)
            )

            ref_values = ref_data[indices]
            test_values = test_data[indices]
            diffs = total_diff[indices]

            if len(ref_values) == 0:
                self._unchanged.append(var)
                continue

            self._differences[var] = VariableDifferences(
                np.column_stack(indices),
                ref_values,
                test_values,
                diffs,
            )


def _allowed_change(
        ref_data: np.ndarray,
        ref_tolerance: float,
        floor_tolerance: float
) -> np.ndarray:
    """
    The largest change at each point that still counts as no change: a fraction of the
    reference value there, but never less than a fraction of the variable's average size.
    The floor matters where the reference is at or near zero.
    """
    # NaN and infinite references get no allowance of their own and don't affect the average
    magnitude = np.ma.masked_invalid(np.abs(ref_data))
    average = magnitude.mean() if magnitude.count() else 0.0
    return np.maximum(magnitude.filled(0) * ref_tolerance, average * floor_tolerance)
