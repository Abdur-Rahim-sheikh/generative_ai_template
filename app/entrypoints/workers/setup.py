from arq.connections import RedisSettings

from ...config import settings
from .jobs import product_photography, realistic_image

REDIS_SETTINGS = RedisSettings(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    database=settings.REDIS_DB,
    password=settings.REDIS_PASSWORD.get_secret_value(),
)


class WorkerSettings:
    functions = [realistic_image, product_photography]
    redis_settings = REDIS_SETTINGS
    max_jobs = 4
    job_timeout = settings.ARQ_SETTINGS.JOB_TIMEOUT
    keep_result = 1800
    max_tries = 3
