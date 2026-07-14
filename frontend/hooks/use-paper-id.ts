"use client";

import { useEffect, useState } from "react";
import { PAPER_ID_KEY } from "@/lib/constants";

export function usePaperId() {
  const [paperId, setPaperIdState] = useState<string>("");

  useEffect(() => {
    const value = window.localStorage.getItem(PAPER_ID_KEY) ?? "";
    setPaperIdState(value);
  }, []);

  const setPaperId = (value: string) => {
    window.localStorage.setItem(PAPER_ID_KEY, value);
    setPaperIdState(value);
  };

  return { paperId, setPaperId };
}

