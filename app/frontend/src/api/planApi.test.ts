import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ru } from "../locales/ru";
import { makeTask, sampleTasks } from "../test/fixtures";
import {
  exportExcel,
  fetchSeedPlan,
  importExcel,
  recalculatePlan,
  sendChatMessage,
} from "./planApi";

const API_BASE_URL = "http://localhost:8000";

function mockFetchResponse(
  options: {
    ok?: boolean;
    status?: number;
    json?: unknown;
    blob?: Blob;
    text?: string;
  } = {},
) {
  const {
    ok = true,
    status = 200,
    json,
    blob,
    text = "",
  } = options;

  return vi.fn().mockResolvedValue({
    ok,
    status,
    json: vi.fn().mockResolvedValue(json),
    blob: vi.fn().mockResolvedValue(blob ?? new Blob()),
    text: vi.fn().mockResolvedValue(text),
  } as unknown as Response);
}

describe("planApi", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  describe("fetchSeedPlan", () => {
    it("returns seed plan on success", async () => {
      const plan = { tasks: sampleTasks };
      vi.mocked(fetch).mockImplementation(
        mockFetchResponse({ json: plan }),
      );

      await expect(fetchSeedPlan()).resolves.toEqual(plan);
      expect(fetch).toHaveBeenCalledWith(`${API_BASE_URL}/api/plan/seed`, undefined);
    });

    it("throws detail string from error response", async () => {
      vi.mocked(fetch).mockImplementation(
        mockFetchResponse({
          ok: false,
          status: 400,
          json: { detail: "Некорректный план" },
        }),
      );

      await expect(fetchSeedPlan()).rejects.toThrow("Некорректный план");
    });

    it("network failure throws localized message", async () => {
      vi.mocked(fetch).mockRejectedValue(new TypeError("Failed to fetch"));

      await expect(fetchSeedPlan()).rejects.toThrow(ru.errors.network);
    });
  });

  describe("recalculatePlan", () => {
    it("posts tasks with null project start by default", async () => {
      const response = { tasks: sampleTasks };
      vi.mocked(fetch).mockImplementation(
        mockFetchResponse({ json: response }),
      );

      await expect(recalculatePlan(sampleTasks)).resolves.toEqual({ tasks: sampleTasks });

      expect(fetch).toHaveBeenCalledWith(`${API_BASE_URL}/api/plan/recalculate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          tasks: sampleTasks,
          project_start_date: null,
        }),
      });
    });

    it("throws first validation message from detail array", async () => {
      vi.mocked(fetch).mockImplementation(
        mockFetchResponse({
          ok: false,
          status: 422,
          json: { detail: [{ msg: "duration must be positive" }] },
        }),
      );

      await expect(recalculatePlan(sampleTasks)).rejects.toThrow(
        "duration must be positive",
      );
    });
  });

  describe("importExcel", () => {
    it("uploads file as multipart form data", async () => {
      const plan = { tasks: sampleTasks };
      const file = new File(["excel"], "plan.xlsx", {
        type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
      });
      vi.mocked(fetch).mockImplementation(
        mockFetchResponse({ json: plan }),
      );

      await expect(importExcel(file)).resolves.toEqual(plan);

      const [, requestInit] = vi.mocked(fetch).mock.calls[0] ?? [];
      expect(requestInit?.method).toBe("POST");
      expect(requestInit?.body).toBeInstanceOf(FormData);
      expect((requestInit?.body as FormData).get("file")).toBe(file);
      expect(fetch).toHaveBeenCalledWith(`${API_BASE_URL}/api/plan/import-excel`, requestInit);
    });

    it("falls back to generic http status message for non-json errors", async () => {
      const file = new File(["excel"], "plan.xlsx");
      vi.mocked(fetch).mockImplementation(
        vi.fn().mockResolvedValue({
          ok: false,
          status: 400,
          json: vi.fn().mockRejectedValue(new Error("invalid json")),
        } as unknown as Response),
      );

      await expect(importExcel(file)).rejects.toThrow(ru.errors.httpStatus(400));
    });
  });

  describe("exportExcel", () => {
    it("posts plan json and returns blob", async () => {
      const blob = new Blob(["excel"], {
        type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
      });
      vi.mocked(fetch).mockImplementation(
        mockFetchResponse({ blob }),
      );

      const plan = { tasks: sampleTasks };
      await expect(exportExcel(plan)).resolves.toBe(blob);

      expect(fetch).toHaveBeenCalledWith(`${API_BASE_URL}/api/plan/export-excel`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(plan),
      });
    });

    it("throws on http error", async () => {
      vi.mocked(fetch).mockImplementation(
        mockFetchResponse({
          ok: false,
          status: 400,
          json: { detail: "Пустой план" },
        }),
      );

      await expect(exportExcel({ tasks: [] })).rejects.toThrow("Пустой план");
    });
  });

  describe("sendChatMessage", () => {
    it("posts message and current tasks", async () => {
      const response = {
        assistant_message: "Заглушка",
        tasks: sampleTasks,
      };
      vi.mocked(fetch).mockImplementation(
        mockFetchResponse({ json: response }),
      );

      await expect(sendChatMessage("Привет", sampleTasks)).resolves.toEqual(response);

      expect(fetch).toHaveBeenCalledWith(`${API_BASE_URL}/api/plan/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: "Привет", tasks: sampleTasks }),
      });
    });

    it("throws generic http status message on server error", async () => {
      vi.mocked(fetch).mockImplementation(
        mockFetchResponse({
          ok: false,
          status: 500,
          json: {},
        }),
      );

      await expect(sendChatMessage("Привет", [makeTask()])).rejects.toThrow(
        ru.errors.httpStatus(500),
      );
    });
  });
});
