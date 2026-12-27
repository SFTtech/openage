// Copyright 2026+ the openage authors. See copying.md for legal info.

#include <cstddef>
#include <functional>
#include <memory>
#include <vector>

#include <eigen3/Eigen/Dense>

#include "event/event_loop.h"
#include "gamestate/component/api/selectable.h"
#include "gamestate/component/internal/ownership.h"
#include "gamestate/component/internal/position.h"
#include "gamestate/event/drag_select.h"
#include "gamestate/game_entity.h"
#include "gamestate/game_state.h"
#include "gamestate/types.h"
#include "testing/testing.h"
#include "time/time.h"

import nyan;


namespace openage::gamestate::tests {

void drag_select_owner() {
	auto loop = std::make_shared<openage::event::EventLoop>();
	auto state = std::make_shared<GameState>(nyan::Database::create(), loop);
	nyan::Object ability{};

	// Both entities are inside the same selection rectangle.
	for (player_id_t owner = 0; owner < 2; ++owner) {
		auto entity = std::make_shared<GameEntity>(10 + owner);
		entity->add_component(std::make_shared<component::Ownership>(loop, owner, time::TIME_ZERO));
		entity->add_component(std::make_shared<component::Position>(loop));
		entity->add_component(std::make_shared<component::Selectable>(loop, ability));
		state->add_game_entity(entity);
	}

	event::DragSelectHandler handler;
	// The controller supplies a size_t in both events.
	for (size_t controlled = 0; controlled < 2; ++controlled) {
		std::vector<entity_id_t> selected;
		std::function<void(std::vector<entity_id_t>)> select = [&](const auto &ids) {
			selected = ids;
		};
		const event::DragSelectHandler::param_map params{
			{"controlled", controlled},
			{"drag_start", Eigen::Vector2f{-1, -1}},
			{"drag_end", Eigen::Vector2f{1, 1}},
			{"select_cb", select},
		};
		handler.invoke(*loop, nullptr, state, time::TIME_ZERO, params);

		TESTEQUALS(selected.size(), 1u);
		TESTEQUALS(selected.front(), 10 + controlled);
	}
}

} // namespace openage::gamestate::tests
