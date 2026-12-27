// Copyright 2026+ the openage authors. See copying.md for legal info.

#include <memory>
#include <string>

#include "assets/mod_manager.h"
#include "assets/modpack.h"
#include "event/event_loop.h"
#include "gamestate/game_state.h"
#include "gamestate/terrain_chunk.h"
#include "gamestate/terrain_factory.h"
#include "testing/testing.h"

import nyan;


namespace openage::gamestate::tests {

void terrain_sessions() {
	// A single tile exercises the modpack lookup without converted assets.
	auto db = nyan::Database::create();
	db->load("de2_base/data/terrain/foundation/foundation.nyan", [](const std::string &name) {
		return std::make_shared<nyan::File>(name, "!version 1\n\nFoundation():\n    value : int = 1\n");
	});

	auto first_chunk = [&](bool active) {
		auto loop = std::make_shared<openage::event::EventLoop>();
		auto state = std::make_shared<GameState>(db, loop);
		assets::ModpackInfo pack{};
		pack.id = "de2_base";
		auto mods = std::make_shared<assets::ModManager>(pack.path);
		if (active) {
			mods->register_modpack(pack);
			mods->activate_modpacks({pack.id});
		}
		state->set_mod_manager(mods);

		TerrainFactory factory;
		return factory.add_chunk(state, {1, 1}, {0, 0});
	};

	const auto first = first_chunk(true);
	TESTEQUALS(first->get_tiles().size(), 1u);
	TESTEQUALS(first_chunk(false)->get_tiles().size(), 0u);
	const auto again = first_chunk(true);
	TESTEQUALS(again->get_tiles().size(), 1u);
	TESTEQUALS(again->get_tile(0).terrain_asset_path, first->get_tile(0).terrain_asset_path);
}

} // namespace openage::gamestate::tests
