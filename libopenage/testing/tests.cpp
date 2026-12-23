// Copyright 2026+ the openage authors. See copying.md for legal info.

#include <limits>

#include "testing/testing.h"


namespace openage::testing::tests {

void float_comparison() {
	const auto nan = std::numeric_limits<double>::quiet_NaN();
	TESTTHROWS(TESTEQUALS_FLOAT(nan, 1.0, 0.25));
	TESTTHROWS(TESTEQUALS_FLOAT(1.0, nan, 0.25));
	TESTTHROWS(TESTEQUALS_FLOAT(nan, nan, 0.25));
	TESTTHROWS(TESTEQUALS_FLOAT(1.0, 1.0, nan));

	// Values exactly on either tolerance bound should still pass.
	TESTEQUALS_FLOAT(0.75, 1.0, 0.25);
	TESTEQUALS_FLOAT(1.25, 1.0, 0.25);
	TESTTHROWS(TESTEQUALS_FLOAT(0.5, 1.0, 0.25));
	TESTTHROWS(TESTEQUALS_FLOAT(1.5, 1.0, 0.25));
}

} // namespace openage::testing::tests
