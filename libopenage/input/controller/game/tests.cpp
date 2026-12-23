// Copyright 2026+ the openage authors. See copying.md for legal info.

#include "input/controller/game/controller.h"
#include "testing/testing.h"


namespace openage::input::game::tests {

void selection_by_faction() {
	Controller controller{{0, 1}, 0};
	controller.set_selected(0, {10, 11});

	// Neither a rejected switch nor reselecting the same faction changes the selection.
	controller.set_control(2);
	controller.set_control(0);
	const auto &original = controller.get_selected();
	TESTEQUALS(original.size(), 2);
	TESTEQUALS(original.at(0), 10);

	controller.set_control(1);
	TESTEQUALS(controller.get_controlled(), 1);
	TESTEQUALS(controller.get_selected().empty(), true);
	TESTEQUALS(original.size(), 2);

	// A late result from the previous faction must not replace a new selection.
	controller.set_selected(1, {20});
	controller.set_selected(0, {11});
	const auto current = controller.get_selected();
	TESTEQUALS(current.size(), 1);
	TESTEQUALS(current.at(0), 20);

	controller.set_selected(1, {});
	TESTEQUALS(controller.get_selected().empty(), true);
}

} // namespace openage::input::game::tests
