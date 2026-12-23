// Copyright 2015-2024 the openage authors. See copying.md for legal info.

#include "window.h"

#include <QWindow>
#include <QtNumeric>

#include "opengl/window.h"
#include "window_event_handler.h"


namespace openage::renderer {

std::shared_ptr<Window> Window::create(const std::string &title,
                                       window_settings settings) {
	// currently we only have a functional GL window
	// TODO: support other renderer windows
	//       and add some selection mechanism.
	return std::make_shared<opengl::GlWindow>(title, settings);
}


Window::Window(size_t width, size_t height) :
	size{width, height}, event_handler{std::make_shared<WindowEventHandler>()} {}


const util::Vector2s &Window::get_size() const {
	return this->size;
}

double Window::get_scale() const {
	return this->scale_dpr;
}

// Round once per axis, as Qt does for a device-independent window size.
// Multiplying Vector2s by a ratio converts the ratio to size_t first.
static constexpr size_t framebuffer_extent(size_t logical, double scale) {
	return static_cast<size_t>(qRound(logical * scale));
}

static_assert(framebuffer_extent(1920, 1.0) == 1920);
static_assert(framebuffer_extent(1920, 2.0) == 3840);
static_assert(framebuffer_extent(641, 1.5) == 962);

util::Vector2s Window::get_framebuffer_size() const {
	return {framebuffer_extent(this->size[0], this->scale_dpr),
	        framebuffer_extent(this->size[1], this->scale_dpr)};
}

bool Window::should_close() const {
	return this->should_be_closed;
}

void Window::add_mouse_button_callback(const mouse_button_cb_t &cb) {
	this->on_mouse_button.push_back(cb);
}

void Window::add_mouse_move_callback(const mouse_move_cb_t &cb) {
	this->on_mouse_move.push_back(cb);
}

void Window::add_mouse_wheel_callback(const mouse_wheel_cb_t &cb) {
	this->on_mouse_wheel.push_back(cb);
}

void Window::add_key_callback(const key_cb_t &cb) {
	this->on_key.push_back(cb);
}

void Window::add_framebuffer_resize_callback(const std::function<void(size_t, size_t)> &cb) {
	this->add_resize_callback([cb](size_t width, size_t height, double scale) {
		cb(framebuffer_extent(width, scale), framebuffer_extent(height, scale));
	});
}

void Window::add_resize_callback(const resize_cb_t &cb) {
	this->on_resize.push_back(cb);
}

const std::shared_ptr<QWindow> &Window::get_qt_window() const {
	return this->window;
}

void Window::close() {
	this->window->close();
}


} // namespace openage::renderer
