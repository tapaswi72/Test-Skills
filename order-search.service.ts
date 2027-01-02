import { Injectable } from '@angular/core';
import { Observable, of } from 'rxjs';
import { delay } from 'rxjs/operators';

@Injectable({ providedIn: 'root' })
export class OrderSearchService {
  private readonly numbers = ['ORD-204', 'RET-002', 'ORD-101'];

  search(query: string): Observable<string[]> {
    const prefix = query.trim().toUpperCase();
    if (!prefix) return of([]);
    const matches = this.numbers
      .filter(number => number.startsWith(prefix))
      .sort()
      .slice(0, 20);
    return of(matches).pipe(delay(prefix.length < 3 ? 500 : 50));
  }
}
