from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Answer, Question, question_Image, Answer_Image
from .tasks import clear_question_cache


@receiver(post_save, sender=Question)
@receiver(post_delete, sender=Question)
def invalidate_question_cache(sender, instance, **kwargs):
    clear_question_cache.delay(instance.id)


@receiver(post_save, sender=Answer)
@receiver(post_delete, sender=Answer)
def invalidate_answer_question_cache(sender, instance, **kwargs):
    clear_question_cache.delay(instance.question_id)


@receiver(post_save, sender=question_Image)
@receiver(post_delete, sender=question_Image)
def invalidate_question_image_cache(sender, instance, **kwargs):
    clear_question_cache.delay(instance.question_id)


@receiver(post_save, sender=Answer_Image)
@receiver(post_delete, sender=Answer_Image)
def invalidate_answer_image_cache(sender, instance, **kwargs):
    clear_question_cache.delay(instance.answer.question_id)
