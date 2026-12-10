from django.db import models


class EmailRecord(models.Model):
    message_id = models.CharField(max_length=255, unique=True)
    thread_id = models.CharField(max_length=255, blank=True)
    sender = models.CharField(max_length=320, blank=True)
    subject = models.CharField(max_length=500, blank=True)
    snippet = models.TextField(blank=True)
    body = models.TextField(blank=True)
    html_body = models.TextField(blank=True, default='')
    received_at = models.DateTimeField(null=True, blank=True)
    category = models.CharField(max_length=40, default='Other')
    confidence = models.FloatField(default=0)
    is_spam = models.BooleanField(default=False)
    meeting_date = models.DateTimeField(null=True, blank=True)
    unsubscribe_candidate = models.BooleanField(default=False)
    unsubscribe_state = models.CharField(max_length=20, default='')
    processed_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-received_at', '-processed_at']


class CalendarReminder(models.Model):
    email = models.ForeignKey(EmailRecord, on_delete=models.CASCADE)
    event_title = models.CharField(max_length=500)
    starts_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    external_event_id = models.CharField(max_length=255, blank=True)
    calendar_status = models.CharField(max_length=30, default='pending')


class ReplyDraft(models.Model):
    email = models.ForeignKey(EmailRecord, on_delete=models.CASCADE, related_name='reply_drafts')
    body = models.TextField()
    instruction = models.TextField(blank=True)
    status = models.CharField(max_length=30, default='local_only')
    external_draft_id = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class SyncCursor(models.Model):
    name = models.CharField(max_length=40, unique=True)
    page_token = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)
