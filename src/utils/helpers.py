from PyQt6.QtWidgets import QScroller, QScrollerProperties

def enable_kinetic_scrolling(widget):
    """
    Enables kinetic scrolling (touch/mouse drag to flick) for the given widget's viewport.
    Typically used with QScrollArea, QTableWidget, QListWidget, etc.
    """
    if not hasattr(widget, 'viewport'):
        return

    QScroller.grabGesture(widget.viewport(), QScroller.ScrollerGestureType.LeftMouseButtonGesture)
    scroller = QScroller.scroller(widget.viewport())
    props = scroller.scrollerProperties()
    
    # Optional: tweak overshoot policies to avoid rubber-banding if preferred
    props.setScrollMetric(QScrollerProperties.ScrollMetric.VerticalOvershootPolicy, QScrollerProperties.OvershootPolicy.OvershootAlwaysOff)
    props.setScrollMetric(QScrollerProperties.ScrollMetric.HorizontalOvershootPolicy, QScrollerProperties.OvershootPolicy.OvershootAlwaysOff)
    
    scroller.setScrollerProperties(props)
