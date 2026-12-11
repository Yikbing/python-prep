# Serverless handler layout

Local test (Python 3.10+): `python -m unittest discover -s tests -v`

For AWS SAM, use Python 3.13 for the configured runtime. From this root, `sam validate` checks the template; `sam build` prepares the function. With SAM CLI and Docker installed, `sam local start-api` exposes GET /greeting?name=reader locally.

Cloud deployment is a separate account/configuration step. This example has not been deployed to AWS. The local Python handler test has been run; the SAM runtime/container workflow requires those additional tools.

Follow template.yaml: CodeUri -> functions/greeting, Handler handler.handler -> handler.py function handler, Events -> GET /greeting. The cloud runtime starts the function; there is no custom serve_forever loop.

References:
https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-resource-function.html
https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-property-function-api.html
