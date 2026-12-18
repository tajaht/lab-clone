"use client";

import {
  useEffect,
  useState,
} from "react";

import { ConnectionStatusBadge } from "@/components/status/ConnectionStatusBadge";
import { fetchBackendHealth } from "@/lib/api/labCloneApiClient";

type BackendConnectionStatus =
  | "connected"
  | "degraded"
  | "not-connected";

interface BackendConnectionStatusBadgeProps {
  darkSurface?: boolean;
}

const backendHealthRefreshIntervalMilliseconds =
  5000;

export function BackendConnectionStatusBadge({
  darkSurface = false,
}: BackendConnectionStatusBadgeProps) {
  const [
    backendConnectionStatus,
    setBackendConnectionStatus,
  ] =
    useState<BackendConnectionStatus>(
      "not-connected",
    );

  useEffect(() => {
    let isStatusComponentMounted = true;

    async function refreshBackendConnectionStatus() {
      try {
        const backendHealthResponse =
          await fetchBackendHealth();

        if (!isStatusComponentMounted) {
          return;
        }

        setBackendConnectionStatus(
          backendHealthResponse
            .edu_afm_artifacts_available
            ? "connected"
            : "degraded",
        );
      } catch {
        if (isStatusComponentMounted) {
          setBackendConnectionStatus(
            "not-connected",
          );
        }
      }
    }

    void refreshBackendConnectionStatus();

    const backendHealthRefreshInterval =
      window.setInterval(
        () => {
          void refreshBackendConnectionStatus();
        },
        backendHealthRefreshIntervalMilliseconds,
      );

    return () => {
      isStatusComponentMounted = false;

      window.clearInterval(
        backendHealthRefreshInterval,
      );
    };
  }, []);

  return (
    <ConnectionStatusBadge
      connectionLabel="Backend"
      connectionStatus={
        backendConnectionStatus
      }
      darkSurface={darkSurface}
    />
  );
}