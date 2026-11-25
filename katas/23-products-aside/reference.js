export function productsAside(values) {
  const output = Array(values.length).fill(1);
  let left = 1;
  for (let index = 0; index < values.length; index++) {
    const value = values[index];
    output[index] = left;
    left *= value;
  }
  let right = 1;
  for (let index = values.length - 1; index >= 0; index--) {
    output[index] *= right;
    right *= values[index];
  }
  return output;
}
