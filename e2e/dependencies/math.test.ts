import { test } from "node:test";
import assert from "node:assert/strict";
import { double } from "./math.ts";

test("double", () => assert.equal(double(21), 42));
