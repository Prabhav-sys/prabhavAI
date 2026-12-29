
import mongoose from "mongoose";

const resumeSchema = new mongoose.Schema(
    {
        firebaseUid: {
            type: String,
            required: true,
            index: true
        },

        originalName: {
            type: String,
            required: true,
            maxlength: 255
        },

        storedName: {
            type: String,
            required: true,
            unique: true
        },

        // Legacy uploads (pre-storage-migration) kept the PDF on the
        // server's local disk. That filesystem is ephemeral on hosts
        // such as Render's free tier, so the path may point at a file
        // that no longer exists. Kept only as a read fallback.
        storagePath: {
            type: String,
            default: null
        },

        // The PDF bytes themselves. Stored in MongoDB (which the app
        // already requires) instead of local disk so uploads survive
        // restarts, redeploys, and instance spin-downs. `select: false`
        // keeps the bytes out of every query/response unless a caller
        // explicitly asks for them with `.select("+fileData")`.
        fileData: {
            type: Buffer,
            select: false,
            default: null
        },

        mimeType: {
            type: String,
            default: "application/pdf"
        },

        size: {
            type: Number,
            required: true
        },

        status: {
            type: String,
            enum: ["UPLOADED", "PROCESSING", "COMPLETED", "FAILED"],
            default: "UPLOADED",
            index: true
        },

        aiResumeId: {
            type: String,
            default: null
        },

        pageCount: {
            type: Number,
            default: 0
        },

        indexedChunks: {
            type: Number,
            default: 0
        },

        analysis: {
            type: mongoose.Schema.Types.Mixed,
            default: null
        },

        errorMessage: {
            type: String,
            default: null
        },

        reanalyzingAt: {
            type: Date,
            default: null
        },

        lastReanalysisKey: {
            type: String,
            default: null
        }
    },
    {
        timestamps: true
    }
);

resumeSchema.index({ firebaseUid: 1, createdAt: -1 });

const Resume = mongoose.model("Resume", resumeSchema);

export default Resume;
