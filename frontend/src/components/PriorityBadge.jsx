/**
 * PriorityBadge Component
 *
 * Displays task priority as a colored badge.
 * Shows "AI" indicator when priority was predicted by ML model.
 *
 * Educational Notes:
 * - Visual feedback helps users understand ML predictions
 * - Color coding (red/orange/green) follows common UX conventions
 * - Confidence score shown in tooltip for transparency
 */

export default function PriorityBadge({ priority, confidence, isPredicted }) {
    if (!priority) return null;

    // Determine badge class based on priority level
    const priorityClass = `priority-badge priority-${priority.toLowerCase()}`;

    // Create tooltip text with confidence if predicted
    const tooltipText = isPredicted
        ? `ML Predicted (${Math.round((confidence || 0) * 100)}% confidence)`
        : 'User Set';

    return (
        <span className={priorityClass} title={tooltipText}>
            {priority}
            {isPredicted && <span className="ml-indicator">AI</span>}
        </span>
    );
}
