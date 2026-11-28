
from django.contrib.auth.models import User
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from .models import Notification


def send_notification(recipient, title, message, link=''):

    notification = Notification.objects.create(
        recipient=recipient,
        title=title,
        message=message,
        link=link
    )

    channel_layer = get_channel_layer()

    async_to_sync(channel_layer.group_send)(
        f"user_{recipient.id}",
        {
            "type": "send.notification",
            "title": title,
            "message": message,
            "link": link,
        }
    )

    return notification


def notify_group(group_name, title, message, link=''):

    users = User.objects.filter(
        groups__name=group_name,
        is_active=True
    ).distinct()

    for user in users:
        send_notification(user, title, message, link)


def notify_admins(title, message, link=''):

    admins = User.objects.filter(
        is_active=True
    ).filter(
        groups__name='Admin'
    ) | User.objects.filter(
        is_active=True,
        is_superuser=True
    )

    for user in admins.distinct():
        send_notification(user, title, message, link)
