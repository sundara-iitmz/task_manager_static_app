// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// ==================== API HELPER FUNCTIONS ====================

/**
 * Make API request with error handling
 */
async function apiRequest(endpoint, method = 'GET', data = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
            }
        };

        if (data) {
            options.body = JSON.stringify(data);
        }

        const response = await fetch(`${API_BASE_URL}${endpoint}`, options);

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || `HTTP Error: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

/**
 * GET all tasks from backend
 */
export async function fetchAllTasks() {
    try {
        const response = await apiRequest('/tasks');
        return response.tasks || [];
    } catch (error) {
        console.error('Failed to fetch tasks:', error);
        throw error;
    }
}

/**
 * GET single task by ID
 */
export async function fetchTask(taskId) {
    try {
        const response = await apiRequest(`/tasks/${taskId}`);
        return response.task;
    } catch (error) {
        console.error('Failed to fetch task:', error);
        throw error;
    }
}

/**
 * POST - Create new task
 */
export async function createTaskAPI(title, description = '') {
    try {
        const response = await apiRequest('/tasks', 'POST', {
            title: title,
            description: description,
            status: 'pending'
        });
        return response.task;
    } catch (error) {
        console.error('Failed to create task:', error);
        throw error;
    }
}

/**
 * PUT - Update task
 */
export async function updateTaskAPI(taskId, updates) {
    try {
        const response = await apiRequest(`/tasks/${taskId}`, 'PUT', updates);
        return response.task;
    } catch (error) {
        console.error('Failed to update task:', error);
        throw error;
    }
}

/**
 * DELETE - Delete task
 */
export async function deleteTaskAPI(taskId) {
    try {
        await apiRequest(`/tasks/${taskId}`, 'DELETE');
        return true;
    } catch (error) {
        console.error('Failed to delete task:', error);
        throw error;
    }
}

/**
 * Convert backend task format to frontend format
 */
export function convertBackendTask(backendTask) {
    return {
        id: backendTask.id,
        text: backendTask.title,
        description: backendTask.description || '',
        completed: backendTask.status === 'completed',
        status: backendTask.status,
        priority: backendTask.priority,
        predictedPriority: backendTask.predicted_priority,
        priorityConfidence: backendTask.priority_confidence,
        createdAt: backendTask.created_at,
        updatedAt: backendTask.updated_at
    };
}

/**
 * Check if backend is available
 */
export async function checkBackendAvailability() {
    try {
        const response = await fetch(`${API_BASE_URL}/tasks`);
        return response.ok;
    } catch (error) {
        console.warn('Backend not available:', error);
        return false;
    }
}

// ==================== ML PREDICTION API ====================

/**
 * POST - Predict priority for task text
 */
export async function predictPriority(title, description = '') {
    try {
        const response = await apiRequest('/predict-priority', 'POST', {
            title: title,
            description: description
        });
        return response;
    } catch (error) {
        console.error('Failed to predict priority:', error);
        throw error;
    }
}

/**
 * POST - Predict and optionally save priority for existing task
 */
export async function predictTaskPriority(taskId, save = false) {
    try {
        const endpoint = `/tasks/${taskId}/predict${save ? '?save=true' : ''}`;
        const response = await apiRequest(endpoint, 'POST');
        return response;
    } catch (error) {
        console.error('Failed to predict task priority:', error);
        throw error;
    }
}

/**
 * GET - Check ML model status
 */
export async function checkMLStatus() {
    try {
        const response = await apiRequest('/ml/status');
        return response;
    } catch (error) {
        console.warn('ML status check failed:', error);
        return { model_loaded: false };
    }
}
