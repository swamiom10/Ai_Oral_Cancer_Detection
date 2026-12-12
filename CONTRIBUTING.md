# Contributing

## Workflow
1. Create a branch from `main`: `git checkout -b feature/short-description`
2. Make changes, then run `npm install && npm run lint`.
3. Verify the container: `docker compose up --build` → http://localhost:8080
4. Commit with a clear message (e.g. `feat: add risk factors section`, `fix: escape > in HTML`).
5. Push and open a Pull Request to `main`. CI must pass before merging.

## Releases
Tag a version to publish a versioned image:
```bash
git tag v1.0.0 && git push origin v1.0.0
```
