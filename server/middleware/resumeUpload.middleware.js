
import multer from "multer";
import path from "path";
import env from "../config/env.js";
import AppError from "../utils/AppError.js";

// Keep the upload in memory (`req.file.buffer`) instead of writing it to
// local disk. Hosts such as Render's free tier have an ephemeral
// filesystem that is wiped on spin-down/redeploy, which silently lost
// previously uploaded resumes. The buffer is persisted in MongoDB by
// the resume service (see `Resume.fileData`).
const upload = multer({
    storage: multer.memoryStorage(),

    limits: {
        fileSize: env.maxResumeSizeMb * 1024 * 1024,
        files: 1
    },

    fileFilter: (req, file, cb) => {
        if (
            file.mimetype !== "application/pdf" ||
            path.extname(file.originalname).toLowerCase() !== ".pdf"
        ) {
            return cb(new AppError("Only PDF files are accepted.", 415));
        }

        cb(null, true);
    }
});

export const uploadResume = upload.single("resume");
