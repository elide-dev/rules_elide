import isOdd from "is-odd";

export function double(value: number): number {
  if (!isOdd(value)) throw new Error("odd number required");
  return value * 2;
}
