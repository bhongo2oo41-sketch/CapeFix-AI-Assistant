"""Pydantic schemas: the shapes of API requests and responses.

Schemas are kept separate from ORM models on purpose: the database structure
can change without changing the public API, and we never accidentally expose
internal fields (such as ``token_hash``).
"""
