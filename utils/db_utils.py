import os
from datetime import datetime, timezone
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from supabase import Client, create_client


load_dotenv()


def get_secret(name: str) -> str:
    """
    Read secrets from .env locally or
    Streamlit Secrets after deployment.
    """

    value = os.getenv(name)

    if value:
        return value

    try:
        return str(st.secrets[name])

    except (KeyError, FileNotFoundError):
        raise RuntimeError(
            f"Missing required secret: {name}"
        )


@st.cache_resource
def get_supabase_client() -> Client:
    """
    Create the Supabase connection.
    """

    url = get_secret(
        "SUPABASE_URL"
    )

    key = get_secret(
        "SUPABASE_SECRET_KEY"
    )

    return create_client(
        url,
        key,
    )


def utc_now() -> str:
    """
    Current UTC timestamp.
    """

    return datetime.now(
        timezone.utc
    ).isoformat()


def register_participant(
    participant_data: dict[str, Any],
):
    """
    Create or update a participant.
    """

    client = get_supabase_client()

    participant_data[
        "last_updated_at"
    ] = utc_now()

    (
        client
        .table("participants")
        .upsert(
            participant_data,
            on_conflict="participant_id",
        )
        .execute()
    )


def update_participant(
    participant_id: str,
    **updates,
):
    """
    Update participant progress.
    """

    client = get_supabase_client()

    updates[
        "last_updated_at"
    ] = utc_now()

    (
        client
        .table("participants")
        .update(updates)
        .eq(
            "participant_id",
            participant_id,
        )
        .execute()
    )


def save_task_result(
    result: dict[str, Any],
):
    """
    Save one completed experimental task.
    """

    client = get_supabase_client()

    (
        client
        .table("task_results")
        .upsert(
            result,
            on_conflict=(
                "participant_id,"
                "task_number"
            ),
        )
        .execute()
    )


def save_final_preference(
    result: dict[str, Any],
):
    """
    Save final task preference.
    """

    client = get_supabase_client()

    (
        client
        .table("final_preferences")
        .upsert(
            result,
            on_conflict="participant_id",
        )
        .execute()
    )