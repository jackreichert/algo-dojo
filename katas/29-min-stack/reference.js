export class MinStack {
  constructor() {
    this._items = [];
  }

  push(value) {
    const current = this._items.length === 0
      ? value
      : Math.min(value, this._items[this._items.length - 1][1]);
    this._items.push([value, current]);
  }

  pop() {
    if (this._items.length === 0) {
      throw new Error("empty");
    }
    return this._items.pop()[0];
  }

  top() {
    if (this._items.length === 0) {
      throw new Error("empty");
    }
    return this._items[this._items.length - 1][0];
  }

  minimum() {
    if (this._items.length === 0) {
      throw new Error("empty");
    }
    return this._items[this._items.length - 1][1];
  }
}
