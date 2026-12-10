import os
from datetime import timedelta
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.core.paginator import Paginator
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import EmailRecord, CalendarReminder, ReplyDraft
from .services import IntegrationError, sync_inbox, unsubscribe_email, write_reply, save_gmail_draft, fetch_message_for_reply, readable_email_body, sanitize_email_html


def dashboard(request):
    all_records = EmailRecord.objects.exclude(sender='')
    selected_category = request.GET.get('category', '').strip()
    valid_categories = {
        'Meetings', 'Work', 'Job Alerts', 'Bills & Finance',
        'Movies & Entertainment', 'Newsletters', 'Shopping', 'Travel',
        'Personal', 'Spam', 'Other',
    }
    if selected_category not in valid_categories:
        selected_category = ''
    records = all_records.filter(category=selected_category) if selected_category else all_records
    page_obj = Paginator(records, 10).get_page(request.GET.get('page'))
    subscriptions = all_records.filter(unsubscribe_candidate=True, unsubscribe_state='')
    subscription_page_obj = Paginator(subscriptions, 10).get_page(request.GET.get('subscription_page'))
    categories = {}
    for row in all_records.values_list('category', flat=True):
        key = row.replace(' ', '_').replace('&', '').replace('__', '_')
        categories[key] = categories.get(key, 0) + 1
    context = {
        'records': page_obj.object_list, 'page_obj': page_obj,
        'subscriptions': subscription_page_obj.object_list,
        'subscription_page_obj': subscription_page_obj,
        'record_count': all_records.count(), 'categories': categories,
        'selected_category': selected_category, 'filtered_count': records.count(),
        'meetings': CalendarReminder.objects.filter(starts_at__gte=timezone.now()).order_by('starts_at')[:8],
        'connected': bool(os.getenv('COMPOSIO_API_KEY') and os.getenv('AI_API_KEY')),
        'model_name': os.getenv('AI_MODEL', 'gpt-4o-mini'),
    }
    return render(request, 'maildesk/dashboard.html', context)


@require_POST
def sync_mail(request):
    try:
        count = sync_inbox()
        if count:
            messages.success(request, f'Classified {count} new email(s) and marked the fetched messages as read. Sync next 20 to continue through Inbox, Spam, and Sent.')
        else:
            messages.success(request, 'No new emails were found; the fetched messages were marked as read.')
    except IntegrationError as exc:
        messages.error(request, str(exc))
    return redirect('dashboard')


@require_POST
def unsubscribe(request, pk):
    record = get_object_or_404(EmailRecord, pk=pk, unsubscribe_candidate=True)
    # POST is the user's explicit per-sender confirmation.
    try:
        result = unsubscribe_email(record)
        record.unsubscribe_state = 'requested'
        record.save(update_fields=['unsubscribe_state'])
        if result.get('method') == 'web_link':
            messages.success(request, f'The unsubscribe page for {record.sender} responded. The sender may still require confirmation in Gmail or on its website.')
        else:
            messages.success(request, f'Unsubscribe request submitted for {record.sender}. The sender may take time to process it.')
    except IntegrationError as exc:
        messages.error(request, str(exc))
    return redirect('dashboard')


@require_POST
def dismiss_subscription(request, pk):
    record = get_object_or_404(EmailRecord, pk=pk, unsubscribe_candidate=True)
    record.unsubscribe_state = 'keep'
    record.save(update_fields=['unsubscribe_state'])
    return redirect('dashboard')


def draft_reply(request, pk):
    email = get_object_or_404(EmailRecord, pk=pk)
    generated = None
    error = None
    draft_record = None
    instruction = ''
    should_generate = request.method == 'POST'
    auto_generate = request.method == 'GET' and request.GET.get('auto') == '1'
    if auto_generate:
        # A quick browser refresh should reuse the just-created draft instead
        # of generating and saving a duplicate Gmail draft.
        recent_draft = email.reply_drafts.filter(created_at__gte=timezone.now() - timedelta(minutes=10)).first()
        if recent_draft:
            generated = recent_draft.body
            draft_record = recent_draft
            instruction = recent_draft.instruction
            auto_generate = False
            if not email.html_body:
                try:
                    email = fetch_message_for_reply(email)
                except IntegrationError as exc:
                    error = str(exc)
    if should_generate:
        instruction = request.POST.get('instruction', '').strip()[:2000]
        try:
            email = fetch_message_for_reply(email)
            generated = write_reply(email, instruction)
            try:
                external_id = save_gmail_draft(email, generated)
                draft_record = ReplyDraft.objects.create(email=email, body=generated, instruction=instruction, status='saved_to_gmail', external_draft_id=external_id)
            except IntegrationError as exc:
                error = str(exc)
                draft_record = ReplyDraft.objects.create(email=email, body=generated, instruction=instruction, status='local_only')
        except IntegrationError as exc:
            error = str(exc)
    email.body = readable_email_body(email.body)
    email.snippet = readable_email_body(email.snippet)
    email.html_body = sanitize_email_html(email.html_body)
    return render(request, 'maildesk/reply.html', {
        'email': email, 'generated': generated, 'error': error, 'draft_record': draft_record,
        'instruction': instruction, 'previous_drafts': email.reply_drafts.all()[:5],
        'auto_generate': auto_generate,
    })
