import isNumber from "is-number";

export function double(value: number): number {
  if (!isNumber(value)) throw new Error("number required");
  return value * 2;
}
