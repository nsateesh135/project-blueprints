# Lambda container image (also runs locally via the built-in Runtime Interface Emulator)
FROM public.ecr.aws/lambda/python:3.12
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir . --target "${LAMBDA_TASK_ROOT}"
COPY functions/{{project_slug}}/main.py ${LAMBDA_TASK_ROOT}/
CMD ["main.handler"]
