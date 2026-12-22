"""Detect the colored markers used in the Gazebo camera experiments."""

import cv2
import numpy as np


COLORS = {
    'near': ((150, 0, 150), (255, 90, 255)),
    'middle': ((0, 150, 150), (90, 255, 255)),
    'far': ((150, 150, 0), (255, 255, 90)),
}


def marker_center(image, marker):
    """Return the center of the largest matching component, if visible."""
    rows = np.frombuffer(image.data, dtype=np.uint8).reshape(image.height, image.step)
    rgb = rows[:, :image.width * 3].reshape(image.height, image.width, 3)
    mask = cv2.inRange(rgb, *COLORS[marker])
    count, _, stats, centers = cv2.connectedComponentsWithStats(mask)
    if count <= 1:
        return None
    largest = int(np.argmax(stats[1:, cv2.CC_STAT_AREA])) + 1
    if stats[largest, cv2.CC_STAT_AREA] < 25:
        return None
    x, y, width, height = stats[largest, :4]
    if x == 0 or y == 0 or x + width == image.width or y + height == image.height:
        return None
    return centers[largest]
