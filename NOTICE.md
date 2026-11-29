# Third-party notices

No reference-product logos or screenshots are copied into the application. All concept layouts and text are original, with synthetic fixtures.

| Component | Source / license | Use |
|---|---|---|
| OpenZeppelin Contracts 5.4.0 and Merkle Tree 1.0.8 | https://github.com/OpenZeppelin / MIT | Imported dependencies; original notices remain in packages. Paris compatibility decision: ADR 0003. |
| Next.js / React / TypeScript | https://github.com/vercel/next.js / https://github.com/facebook/react / https://github.com/microsoft/TypeScript; MIT/MIT/Apache-2.0 | Foundation scaffold. |
| FastAPI / Pydantic / SQLAlchemy / Alembic | Official Python packages; MIT/MIT/MIT/MIT | Foundation backend. |
| Foundry 1.7.1 | https://github.com/foundry-rs/foundry / MIT or Apache-2.0 | Build/test tools; no source copied. |
| MinIO source 9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a | https://github.com/minio/minio / AGPL-3.0 | Separate optional local development container, synthetic data only; license included in image. Not linked into app. Review maintenance/security before any real evidence use. |
| PostgreSQL | https://www.postgresql.org/ / PostgreSQL License | Local database container. |
| Mailpit 1.34.0 | https://github.com/axllent/mailpit / MIT | Pinned local-only synthetic SMTP inbox. |
| eth-account / eth-abi / eth-keys | https://github.com/ethereum / MIT | EIP-191/EIP-712 encoding and signature recovery; application does not hold user signing keys. |
| PyJWT 2.15.1 / cryptography 50.0.2 / python-multipart 0.0.34 | https://github.com/jpadilla/pyjwt / https://github.com/pyca/cryptography / https://github.com/Kludex/python-multipart; MIT / Apache-2.0 or BSD-3-Clause / Apache-2.0 | App RS256 authentication, snapshot encryption and multipart text uploads. No user wallet signing. |

Dependency lockfiles retain exact versions/integrity. This shortlist does not replace each package’s full license. A project source license has not been selected or granted by the agent; hackathon asks for MIT/Apache-2.0-style permissive licensing, which the owner must choose before publication.
