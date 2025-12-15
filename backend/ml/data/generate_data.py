"""
Synthetic Training Data Generator

This script generates synthetic task data with priority labels for training.
Using synthetic data is a common approach when real labeled data isn't available.

Educational Notes:
- We create patterns that the model can learn (keywords -> priority)
- Balanced classes (equal samples per priority) help prevent bias
- Variety in phrasing helps the model generalize

Run this script to generate training_data.csv:
    python -m ml.data.generate_data
"""

import csv
import random
import os

# Priority labels
HIGH = 2
MEDIUM = 1
LOW = 0

# Templates and keywords for each priority level
HIGH_PRIORITY_TEMPLATES = [
    ("URGENT: {action} {target}", "This is critical and needs immediate attention. {reason}"),
    ("Critical: {action} {target} ASAP", "Production is affected. {reason}"),
    ("{action} {target} - BLOCKER", "This is blocking other work. {reason}"),
    ("Emergency: {action} {target}", "Immediate action required. {reason}"),
    ("Security issue: {action} {target}", "Potential security vulnerability. {reason}"),
    ("Deadline today: {action} {target}", "Must be completed by end of day. {reason}"),
    ("{action} {target} immediately", "Cannot proceed without this. {reason}"),
    ("Production down: {action} {target}", "Users are affected right now. {reason}"),
    ("Customer escalation: {action} {target}", "Customer is waiting for resolution. {reason}"),
    ("High priority: {action} {target}", "This is urgent and important. {reason}"),
]

MEDIUM_PRIORITY_TEMPLATES = [
    ("{action} {target}", "This is important for the next release. {reason}"),
    ("Should {action} {target}", "Needed for upcoming feature. {reason}"),
    ("Review: {action} {target}", "Please review when possible. {reason}"),
    ("Update {target}", "Needs to be updated soon. {reason}"),
    ("Improve {target}", "Would improve user experience. {reason}"),
    ("Add feature: {action} {target}", "Feature request from users. {reason}"),
    ("{action} {target} this week", "Should be done this sprint. {reason}"),
    ("Implement {target}", "Part of planned roadmap. {reason}"),
    ("Enhancement: {action} {target}", "Would be a nice improvement. {reason}"),
    ("Test {target}", "Needs testing coverage. {reason}"),
]

LOW_PRIORITY_TEMPLATES = [
    ("Maybe {action} {target}", "Nice to have when time permits. {reason}"),
    ("Cleanup: {action} {target}", "Code cleanup task. {reason}"),
    ("Refactor {target}", "Technical debt reduction. {reason}"),
    ("Eventually {action} {target}", "No rush on this one. {reason}"),
    ("Nice to have: {action} {target}", "Optional improvement. {reason}"),
    ("Minor: {action} {target}", "Small issue, low impact. {reason}"),
    ("When possible: {action} {target}", "Do when you have spare time. {reason}"),
    ("Documentation: {action} {target}", "Update docs when convenient. {reason}"),
    ("Consider {action} {target}", "Something to think about. {reason}"),
    ("Low priority: {action} {target}", "Not urgent at all. {reason}"),
]

# Vocabulary for filling templates
ACTIONS = [
    "fix", "update", "add", "remove", "change", "implement", "create",
    "delete", "modify", "check", "verify", "test", "review", "optimize",
    "refactor", "debug", "investigate", "resolve", "handle", "configure"
]

TARGETS = [
    "login page", "user authentication", "database connection", "API endpoint",
    "payment system", "email notifications", "search functionality", "dashboard",
    "user profile", "settings page", "file upload", "data export", "reports",
    "navigation menu", "footer links", "error handling", "logging system",
    "cache mechanism", "session management", "password reset", "signup flow",
    "checkout process", "inventory system", "order tracking", "customer portal"
]

REASONS = [
    "Users have reported issues", "This affects multiple customers",
    "Performance is degraded", "Security audit required this",
    "Part of Q4 goals", "Requested by management",
    "Technical debt item", "Code quality improvement",
    "User feedback suggested this", "Analytics show problems",
    "Compliance requirement", "Best practices update"
]


def generate_sample(templates, priority):
    """Generate a single training sample."""
    template = random.choice(templates)
    title_template, desc_template = template

    title = title_template.format(
        action=random.choice(ACTIONS),
        target=random.choice(TARGETS)
    )

    description = desc_template.format(
        reason=random.choice(REASONS)
    )

    return {
        'title': title,
        'description': description,
        'priority': priority
    }


def generate_dataset(samples_per_class=120):
    """
    Generate a balanced dataset with equal samples per class.

    Args:
        samples_per_class: Number of samples for each priority level

    Returns:
        List of sample dictionaries
    """
    dataset = []

    # Generate high priority samples
    for _ in range(samples_per_class):
        dataset.append(generate_sample(HIGH_PRIORITY_TEMPLATES, HIGH))

    # Generate medium priority samples
    for _ in range(samples_per_class):
        dataset.append(generate_sample(MEDIUM_PRIORITY_TEMPLATES, MEDIUM))

    # Generate low priority samples
    for _ in range(samples_per_class):
        dataset.append(generate_sample(LOW_PRIORITY_TEMPLATES, LOW))

    # Shuffle the dataset
    random.shuffle(dataset)

    return dataset


def save_to_csv(dataset, filepath):
    """Save dataset to CSV file."""
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['title', 'description', 'priority'])
        writer.writeheader()
        writer.writerows(dataset)

    print(f"Saved {len(dataset)} samples to {filepath}")


def main():
    """Generate and save training data."""
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, 'training_data.csv')

    # Generate dataset (360 samples total: 120 per class)
    print("Generating synthetic training data...")
    dataset = generate_dataset(samples_per_class=120)

    # Save to CSV
    save_to_csv(dataset, output_path)

    # Print statistics
    print("\nDataset Statistics:")
    print(f"  Total samples: {len(dataset)}")
    print(f"  High priority (2): {sum(1 for d in dataset if d['priority'] == 2)}")
    print(f"  Medium priority (1): {sum(1 for d in dataset if d['priority'] == 1)}")
    print(f"  Low priority (0): {sum(1 for d in dataset if d['priority'] == 0)}")

    # Show a few examples
    print("\nSample entries:")
    for i, sample in enumerate(dataset[:3]):
        print(f"\n  Example {i+1}:")
        print(f"    Title: {sample['title']}")
        print(f"    Description: {sample['description'][:50]}...")
        print(f"    Priority: {['Low', 'Medium', 'High'][sample['priority']]}")


if __name__ == '__main__':
    main()
