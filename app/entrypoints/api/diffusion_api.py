from typing import Annotated

from arq.connections import ArqRedis
from arq.jobs import Job, JobStatus
from fastapi import APIRouter, Depends, HTTPException

from ...config import ProductTitle, app_logger
from ...dependencies import get_job_queue
from ...dependencies.auth import get_user_wallet_id
from ...schemas.common import JobResponse, StatusResponse
from ...schemas.image import PromptAndImageToImageRequest, PromptToImageRequest
from ...utils.image import decode_base64_to_bytes
from ...utils.watermark import auto_watermark

router = APIRouter()


@router.post("/product-image/enqueue")
async def enqueue_product_image(
    request: PromptAndImageToImageRequest,
    wallet_id: Annotated[str, Depends(get_user_wallet_id)],
    queue: ArqRedis = Depends(get_job_queue),
):
    image = decode_base64_to_bytes(b64=request.base64_image)
    prompt = (
        "Keep the product geometry, branding, and color unchanged. Remove the original background entirely."
        + request.prompt
    )
    job = await queue.enqueue_job(
        "product_photography",
        wallet_id,
        ProductTitle.PRODUCT_IMAGE,
        image,
        prompt,
        request.width,
        request.height,
        request.batch,
    )

    return JobResponse(job_id=job.job_id)


@router.post("/realistic-image/enqueue")
async def enqueue_realistic_image(
    request: PromptToImageRequest,
    wallet_id: Annotated[str, Depends(get_user_wallet_id)],
    queue: ArqRedis = Depends(get_job_queue),
):
    job = await queue.enqueue_job(
        "realistic_image",
        wallet_id,
        ProductTitle.REALISTIC_IMAGE,
        request.prompt,
        request.width,
        request.height,
        request.batch,
    )
    return JobResponse(job_id=job.job_id)


@router.get("/get-status/{job_id}")
async def get_status(job_id: str, queue: ArqRedis = Depends(get_job_queue)):
    job = Job(job_id=job_id, redis=queue)
    status = await job.status()

    if status == JobStatus.not_found:
        # further check here
        raise HTTPException(status_code=400, detail="Job id is invalid")

    if status != JobStatus.complete:
        return StatusResponse(
            status=status.value, message=f"Job is in {status.value} state"
        )

    # arq reports "complete" for any finished job, whether it succeeded or raised.
    result_info = await job.result_info()
    if not result_info.success:
        app_logger.error(f"Job {job_id} failed: {result_info.result!r}")
        return StatusResponse(
            status="failed", message="Something went wrong during processing"
        )

    results = [auto_watermark(r) for r in result_info.result]
    return StatusResponse(
        status=status.value, message="Image processed successfully", results=results
    )
