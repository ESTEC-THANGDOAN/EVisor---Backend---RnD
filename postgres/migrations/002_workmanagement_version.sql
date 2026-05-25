-- Migration 002: Add version column to WorkManagement table
-- This column is required by WorkManagement_Processing_function to track upload versions

ALTER TABLE "WorkManagement" ADD COLUMN IF NOT EXISTS "version" INTEGER DEFAULT 1;
