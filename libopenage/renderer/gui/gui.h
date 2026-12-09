// Copyright 2015-2026 the openage authors. See copying.md for legal info.

#pragma once

#include <memory>

#include "renderer/gui/guisys/public/gui_subtree.h"

namespace qtgui {
class GuiRenderer;
class GuiQmlEngine;
class GuiApplication;
} // namespace qtgui

namespace openage {
namespace util {
class Path;
}

namespace renderer {
class Window;

namespace gui {

/**
 * Interface (= HUD) of the game.
 *
 * openage's GUI is Qt-based and uses QML definitions
 * to create buttons, etc. Qt Quick renders the QML scene directly
 * onto the host QQuickWindow on top of the game underlay.
 */
class GUI {
public:
	explicit GUI(std::shared_ptr<qtgui::GuiApplication> app,
	             std::shared_ptr<Window> window,
	             const util::Path &source,
	             const util::Path &rootdir);
	virtual ~GUI() = default;

private:
	/**
	 * Resize the GUI. Propagates the new logical dimensions to the QML root item.
	 *
	 * @param width New width of the GUI.
	 * @param height New height of the GUI.
	 */
	void resize(size_t width, size_t height);

	/**
	 * Reference to the Qt GUI application singleton.
	 */
	std::shared_ptr<qtgui::GuiApplication> application;

	/**
	 * Connects the QML scene to the host QQuickWindow.
	 */
	std::shared_ptr<qtgui::GuiRenderer> gui_renderer;

	/**
	 * Qt QML Engine wrapper.
	 */
	std::shared_ptr<qtgui::GuiQmlEngine> engine;

	/**
	 * Manages Qt QML components and items.
	 */
	qtgui::GuiSubtree subtree;
};

} // namespace gui
} // namespace renderer
} // namespace openage
