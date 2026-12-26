export type OpenPage = {
  asked: string[]
  evaluate(expression: string): Promise<unknown>
  input(method: string, params: Record<string, unknown>): void
  until(expression: string): Promise<void>
}
export type Lost = boolean | 'cut' | 'silent'
export function builtFiles(): Promise<Map<string, string>>
export function withPage<T>(command: string, files: Map<string, string>, path: string,
  lost: (name: string, url: string) => Lost | Promise<Lost>, use: (page: OpenPage) => Promise<T>, before?: string): Promise<T>
