import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";

import { analyzeResumeWithAI } from "../services/aiService.service.js";
import { loadStoredResumeBytes } from "../services/resume.service.js";
import AppError from "../utils/AppError.js";

const PDF_BYTES = Buffer.from("%PDF-1.7\nfake resume content");

test("stored resume bytes come from MongoDB when present", async () => {
    const bytes = await loadStoredResumeBytes({
        fileData: PDF_BYTES,
        storagePath: "/does/not/matter.pdf"
    });

    assert.deepEqual(bytes, PDF_BYTES);
});

test("legacy disk path that no longer exists yields no bytes instead of ENOENT", async () => {
    // Regression test for the production failure: resumes uploaded to the
    // server's ephemeral local disk (e.g. Render free tier) disappear on
    // restart/redeploy, and re-analysis used to crash with an unhandled
    // ENOENT surfaced to the client as a generic 500.
    const bytes = await loadStoredResumeBytes({
        fileData: null,
        storagePath: "/app/private/resumes/5e877366-1e08-49ab-98d4-35750da83004.pdf"
    });

    assert.equal(bytes, null);
});

test("legacy disk file is still readable when it exists", async () => {
    const dir = await fs.mkdtemp(path.join(os.tmpdir(), "prabhavai-resume-"));
    const legacyPath = path.join(dir, "legacy.pdf");
    await fs.writeFile(legacyPath, PDF_BYTES);

    try {
        const bytes = await loadStoredResumeBytes({
            fileData: null,
            storagePath: legacyPath
        });

        assert.deepEqual(bytes, PDF_BYTES);
    } finally {
        await fs.rm(dir, { recursive: true, force: true });
    }
});

test("resume with neither stored bytes nor a disk path yields no bytes", async () => {
    assert.equal(
        await loadStoredResumeBytes({ fileData: null, storagePath: null }),
        null
    );
});

test("AI analysis reports a missing resume file as 410, not a 500", async () => {
    const originalFetch = globalThis.fetch;
    let fetchCalled = false;
    globalThis.fetch = async () => {
        fetchCalled = true;
        throw new Error("fetch must not be called without a file");
    };

    try {
        await assert.rejects(
            analyzeResumeWithAI({
                fileBuffer: null,
                firebaseUid: "test-user",
                resumeId: "test-resume"
            }),
            (error) =>
                error instanceof AppError &&
                error.statusCode === 410 &&
                error.code === "RESUME_FILE_MISSING"
        );
        assert.equal(fetchCalled, false);
    } finally {
        globalThis.fetch = originalFetch;
    }
});

test("AI analysis rejects a non-PDF buffer as 422", async () => {
    await assert.rejects(
        analyzeResumeWithAI({
            fileBuffer: Buffer.from("not a pdf at all"),
            firebaseUid: "test-user",
            resumeId: "test-resume"
        }),
        (error) => error instanceof AppError && error.statusCode === 422
    );
});

test("AI analysis sends the stored PDF bytes to the AI service", async () => {
    const originalFetch = globalThis.fetch;
    let sentBody;
    globalThis.fetch = async (_url, options) => {
        sentBody = options.body;
        return new Response(
            JSON.stringify({
                resume_id: "ai-resume-1",
                page_count: 2,
                indexed_chunks: 3,
                analysis: { summary: "ok" }
            }),
            { status: 200, headers: { "Content-Type": "application/json" } }
        );
    };

    try {
        const result = await analyzeResumeWithAI({
            fileBuffer: PDF_BYTES,
            firebaseUid: "test-user",
            resumeId: "test-resume"
        });

        assert.equal(result.resume_id, "ai-resume-1");
        assert.ok(sentBody instanceof FormData);
        const sentFile = sentBody.get("file");
        assert.ok(sentFile);
        assert.equal(sentBody.get("resume_id"), "test-resume");
        const sentBytes = Buffer.from(await sentFile.arrayBuffer());
        assert.deepEqual(sentBytes, PDF_BYTES);
    } finally {
        globalThis.fetch = originalFetch;
    }
});
