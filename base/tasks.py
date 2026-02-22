from django.core.cache import cache

# Provide a Celery-compatible decorator with a safe fallback so imports don't
# crash when Celery isn't installed yet.
try:
    from celery import shared_task  # type: ignore
except ImportError:  # pragma: no cover
    def shared_task(func=None, **kwargs):
        def decorator(fn):
            def delay(*args, **inner_kwargs):
                return fn(*args, **inner_kwargs)
            fn.delay = delay
            return fn
        return decorator(func) if func else decorator


@shared_task
def clear_question_cache(question_id: int):
    """Remove cached payloads for a question; lightweight and safe to call often."""
    cache.delete(f"question:{question_id}")
    cache.delete("questions_list:all")
