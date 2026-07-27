import type { NextConfig } from "next";

const isGithubPages = process.env.GITHUB_PAGES === "true";
const basePath = isGithubPages ? "/Learning-Platform" : "";

const nextConfig: NextConfig = {
  images: { unoptimized: true },
  env: { NEXT_PUBLIC_BASE_PATH: basePath },
  ...(isGithubPages
    ? { output: "export", basePath, trailingSlash: true }
    : {}),
};

export default nextConfig;
