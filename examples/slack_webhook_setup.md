# Slack Webhook Integration

## Setup Instructions

1. **Create a Slack App:**
   - Go to https://api.slack.com/apps
   - Click "Create New App" → "From scratch"
   - Name your app (e.g., "ML Feature Monitor")
   - Select your workspace

2. **Enable Incoming Webhooks:**
   - Go to "Features" → "Incoming Webhooks"
   - Toggle "Activate Incoming Webhooks" to On
   - Click "Add New Webhook to Workspace"
   - Choose the channel where alerts should be posted
   - Copy the webhook URL

3. **Configure Environment Variables:**
   ```bash
   export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK"
   ```

4. **Test the Integration:**
   ```python
   from src.feature_monitor.alerting import AlertManager, AlertCondition, AlertSeverity
   
   alert_manager = AlertManager()
   condition = AlertCondition(
       feature_name="test_feature",
       metric="PSI",
       value=0.3,
       threshold=0.2,
       severity=AlertSeverity.WARNING
   )
   alert_manager.send_alert(condition)
   ```

## Alert Format

Alerts will appear in Slack with:
- **Severity emojis**: ℹ️ INFO, ⚠️ WARNING, 🚨 CRITICAL
- **Color coding**: Green (INFO), Orange (WARNING), Red (CRITICAL)
- **Structured fields**: Feature name, metric, value, threshold, timestamp

## Example Alert

```
🚨 Feature Alert
Feature: user_engagement_score
Metric: PSI
Value: 0.45
Threshold: 0.4
Severity: CRITICAL
Timestamp: 2024-01-15T10:30:00
```
