// Copyright 2026-2026 the openage authors. See copying.md for legal info.

#include <memory>
#include <vector>

#include "gamestate/terrain_chunk.h"
#include "renderer/stages/terrain/render_entity.h"
#include "testing/testing.h"
#include "time/time.h"


namespace openage::gamestate::tests {

void terrain_chunk_render_update() {
	auto entity = std::make_shared<renderer::terrain::RenderEntity>();
	TerrainChunk empty{{1, 1}, {0, 0}, {}};
	empty.set_render_entity(entity);
	empty.render_update(time::TIME_ZERO);
	TESTEQUALS(entity->is_changed(), false);

	TerrainChunk filled{{1, 1}, {0, 0}, std::vector<TerrainTile>(1)};
	filled.set_render_entity(entity);
	filled.render_update(time::TIME_ZERO);
	TESTEQUALS(entity->is_changed(), true);
	TESTEQUALS(entity->get_vertices().size(), 4u);
}

} // namespace openage::gamestate::tests
