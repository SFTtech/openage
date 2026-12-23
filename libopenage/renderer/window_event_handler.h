// Copyright 2022-2023 the openage authors. See copying.md for legal info.

#pragma once

#include <memory>
#include <optional>
#include <vector>

#include <QObject>
#include <QPointF>


namespace openage::renderer {

/**
 * Filter events of a Qt window so they can be processed by the
 * openage renderer.
 */
class WindowEventHandler : public QObject {
	Q_OBJECT

public:
	/**
	 * Create a new event handler for filtering window events. After creation,
	 * it has to be attached to a QWindow with the installEventFilter() method.
	 *
	 */
	explicit WindowEventHandler(bool queue_input_events = true) :
		queue_input_events{queue_input_events} {}
	~WindowEventHandler() = default;

	/**
	 * Queue input for gameplay after Qt Quick has had a chance to accept it.
	 * A button's release follows the recipient of its press.
	 */
	void route_input(const QEvent &event, std::optional<QPointF> window_position = std::nullopt);

	/**
	 * Filter events of the window the filter is attached to and store them in the
	 * object's event queue.
	 *
	 * We filter these types of events:
	 *     - Key presses
	 *     - Mouse button presses
	 *     - Mouse moves
	 *     - Window resize
	 *     - Window close events
	 *
	 * @param object Window that received the event.
	 * @param event Received event.
	 *
	 * @return false if the event is forwarded to the window, true otherwise.
	 */
	bool eventFilter(QObject *object, QEvent *event) override;

	/**
	 * Fetch all collected events and clear the queue.
	 *
	 * @return List of filtered events.
	 */
	std::vector<std::shared_ptr<QEvent>> pop_events();

private:
	bool queue_input_events;
	Qt::MouseButtons game_buttons;

protected:
	/**
	 * Event queue for window events.
	 */
	std::vector<std::shared_ptr<QEvent>> event_queue;
};
} // namespace openage::renderer
