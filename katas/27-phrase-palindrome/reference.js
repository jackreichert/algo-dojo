function isAlnum(char) {
  return /^[\p{L}\p{N}]$/u.test(char);
}

export function phrasePalindrome(text) {
  let lo = 0;
  let hi = text.length - 1;
  while (lo < hi) {
    while (lo < hi && !isAlnum(text[lo])) {
      lo += 1;
    }
    while (lo < hi && !isAlnum(text[hi])) {
      hi -= 1;
    }
    if (text[lo].toLowerCase() !== text[hi].toLowerCase()) {
      return false;
    }
    lo += 1;
    hi -= 1;
  }
  return true;
}
