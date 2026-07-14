"use client";

import { useUploadPaper } from "@/hooks/use-paper-queries";
import { usePaperId } from "@/hooks/use-paper-id";
import axios from "axios";
import { ChangeEvent, useState } from "react";

function getUploadErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) return detail.map((item) => item.msg).join(", ");
  }
  if (error instanceof Error) return error.message;
  return "Upload failed";
}

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const uploadMutation = useUploadPaper();
  const { paperId, setPaperId } = usePaperId();

  const onFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    setFile(event.target.files?.[0] ?? null);
  };

  const onUpload = async () => {
    if (!file) return;
    try {
      const response = await uploadMutation.mutateAsync(file);
      setPaperId(response.paper_id);
    } catch {
      // Error is surfaced via uploadMutation.error below.
    }
  };

  return (
    <div className="card space-y-4">
      <h1 className="text-2xl font-semibold">Upload Research Paper</h1>
      <input type="file" accept="application/pdf,.pdf" onChange={onFileChange} />
      <button
        type="button"
        onClick={onUpload}
        disabled={!file || uploadMutation.isPending}
        className="rounded-xl bg-zinc-900 px-4 py-2 text-sm text-zinc-100 dark:bg-zinc-100 dark:text-zinc-900"
      >
        {uploadMutation.isPending ? "Uploading..." : "Upload"}
      </button>
      <div className="text-sm text-zinc-500">Active paper_id: {paperId || "None"}</div>
      {uploadMutation.isError ? (
        <div className="rounded-xl border border-red-300 bg-red-50 p-3 text-sm text-red-700 dark:border-red-800 dark:bg-red-950 dark:text-red-300">
          {getUploadErrorMessage(uploadMutation.error)}
        </div>
      ) : null}
      {uploadMutation.data ? (
        <div className="rounded-xl border border-zinc-200 p-3 text-sm dark:border-zinc-700">
          <div>Filename: {uploadMutation.data.filename}</div>
          <div>Pages: {uploadMutation.data.pages}</div>
          <div>Chunks: {uploadMutation.data.chunks}</div>
        </div>
      ) : null}
    </div>
  );
}

