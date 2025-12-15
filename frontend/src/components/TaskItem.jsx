import { useState } from 'react';
import PriorityBadge from './PriorityBadge';

export default function TaskItem({
    task,
    isEditing,
    onToggleTask,
    onEditTask,
    onUpdateTask,
    onDeleteTask,
    onCancelEdit,
    onSetPriority
}) {
    const [editText, setEditText] = useState(task.text);

    const handleSave = async () => {
        if (editText.trim()) {
            await onUpdateTask(task.id, editText);
        }
    };

    const handleKeyDown = (e) => {
        if (e.key === 'Enter') {
            handleSave();
        } else if (e.key === 'Escape') {
            onCancelEdit();
        }
    };

    if (isEditing) {
        return (
            <li className="task-item">
                <input
                    type="checkbox"
                    disabled
                    checked={task.completed}
                />
                <input
                    type="text"
                    className="edit-input"
                    value={editText}
                    onChange={(e) => setEditText(e.target.value)}
                    onKeyDown={handleKeyDown}
                    autoFocus
                />
                <button className="save-btn" onClick={handleSave}>
                    Save
                </button>
                <button className="cancel-btn" onClick={onCancelEdit}>
                    Cancel
                </button>
            </li>
        );
    }

    // Determine which priority to display (user-set takes precedence)
    const displayPriority = task.priority || task.predictedPriority;
    const isPredicted = !task.priority && !!task.predictedPriority;

    return (
        <li className="task-item">
            <input
                type="checkbox"
                checked={task.completed}
                onChange={() => onToggleTask(task.id)}
            />
            <span className={task.completed ? 'completed' : ''}>
                {task.text}
            </span>

            {/* Priority Badge */}
            <PriorityBadge
                priority={displayPriority}
                confidence={task.priorityConfidence}
                isPredicted={isPredicted}
            />

            {/* Priority Selector */}
            {onSetPriority && (
                <select
                    className="priority-select"
                    value={task.priority || ''}
                    onChange={(e) => onSetPriority(task.id, e.target.value || null)}
                    title="Override ML prediction"
                >
                    <option value="">Auto (ML)</option>
                    <option value="Low">Low</option>
                    <option value="Medium">Medium</option>
                    <option value="High">High</option>
                </select>
            )}

            <button
                className="edit-btn"
                onClick={() => {
                    onEditTask(task.id);
                    setEditText(task.text);
                }}
            >
                Edit
            </button>
            <button
                className="delete-btn"
                onClick={() => onDeleteTask(task.id)}
            >
                Delete
            </button>
        </li>
    );
}
