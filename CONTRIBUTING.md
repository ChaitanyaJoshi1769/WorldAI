# Contributing to Atlas Worlds

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the Atlas Worlds project.

## Code of Conduct

We are committed to providing a welcoming and inclusive environment for all contributors. Please treat everyone with respect and read our community guidelines.

## Getting Started

### 1. Setup Development Environment

```bash
# Fork the repository on GitHub
# Clone your fork
git clone https://github.com/YOUR_USERNAME/WorldAI.git
cd WorldAI

# Add upstream remote
git remote add upstream https://github.com/ChaitanyaJoshi1769/WorldAI.git

# Follow development guide
cat DEVELOPMENT.md
```

### 2. Create a Feature Branch

```bash
# Sync with upstream
git fetch upstream
git checkout upstream/main

# Create feature branch
git checkout -b feature/description-of-feature

# Or for bug fixes
git checkout -b fix/description-of-bug
```

## Development Workflow

### Before Making Changes

1. Check existing [Issues](https://github.com/ChaitanyaJoshi1769/WorldAI/issues) and [PRs](https://github.com/ChaitanyaJoshi1769/WorldAI/pulls)
2. Open an issue to discuss major changes
3. Wait for maintainer feedback before starting work

### While Making Changes

1. Keep commits atomic and well-described
2. Write tests for new functionality
3. Update documentation as needed
4. Follow code style conventions

### Code Style

#### Python (FastAPI Services)

```bash
cd services/auth

# Format code
poetry run black auth/

# Lint
poetry run ruff check auth/

# Type checking
poetry run mypy auth/
```

#### TypeScript/JavaScript (Node Services)

```bash
cd services/gateway

# Format code
npm run format

# Lint
npm run lint

# Type check
npm run typecheck

# Build
npm run build
```

### Testing

```bash
# Python tests
cd services/auth
poetry run pytest tests/ -v --cov=auth

# Node tests
cd services/gateway
npm run test

# Run all tests
./scripts/test-all.sh
```

## Commit Messages

We follow conventional commits format:

```
type(scope): brief description

Detailed explanation of changes (if needed).

Fixes #123
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `style`: Formatting, missing semicolons, etc.
- `refactor`: Code refactoring without feature changes
- `perf`: Performance improvements
- `test`: Adding or updating tests
- `chore`: Maintenance tasks, dependencies

### Examples

```
feat(auth): implement JWT token refresh mechanism

- Add refresh token validation
- Implement token rotation
- Add tests for edge cases

Fixes #45
```

```
fix(gateway): handle service timeouts correctly

Prevents gateway from hanging when backend service is slow.
```

## Pull Request Process

### 1. Before Submitting

```bash
# Run all checks locally
npm run lint
npm run typecheck
npm run test
poetry run black --check
poetry run ruff check

# Update documentation
# Update CHANGELOG (if applicable)

# Push branch
git push origin feature/your-feature
```

### 2. Create Pull Request

1. Go to GitHub and create PR from your fork to `main`
2. Fill out the PR template completely
3. Link related issues
4. Add labels (feature, bug, documentation, etc.)
5. Request review from maintainers

### 3. PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Related Issues
Fixes #123

## Testing
- [ ] Tests added/updated
- [ ] All tests passing

## Documentation
- [ ] Updated relevant documentation
- [ ] Updated README if needed
- [ ] Added API docs if applicable

## Checklist
- [ ] Code follows style guidelines
- [ ] No new warnings generated
- [ ] Tests cover new functionality
- [ ] Documentation is clear
```

### 4. Review Process

- At least one maintainer review required
- CI/CD pipeline must pass
- All conversations resolved
- Changes approved

### 5. Merge

Once approved:
- Squash and merge for small changes
- Create merge commit for larger features
- Maintainer will merge and close

## Architecture Decisions

When proposing significant architectural changes:

1. Create an Architecture Decision Record (ADR) - see `docs/architecture/adr/` examples
2. Discuss in issue before implementing
3. Include trade-offs and alternatives
4. Update ARCHITECTURE.md

### ADR Template

See `docs/architecture/adr/0001-example.md` for template.

## Documentation

### Adding New Documentation

1. Create markdown file in appropriate `docs/` subdirectory
2. Include clear title and overview
3. Add to navigation/index
4. Link from README if appropriate

### Updating Existing Docs

- Keep docs synchronized with code
- Add examples for new features
- Update API documentation
- Note deprecations clearly

## Testing Guidelines

### Unit Tests
- Test individual functions/methods
- Mock external dependencies
- Target 80%+ code coverage
- Use descriptive test names

### Integration Tests
- Test service interactions
- Use test databases/Redis
- Clean up after tests
- Test error scenarios

### E2E Tests
- Test complete user workflows
- Use staging environment
- Test critical paths

## Performance Guidelines

- Profile before optimizing
- Benchmark after changes
- Document performance targets
- Keep database queries efficient

## Security Guidelines

- Never commit secrets/credentials
- Use environment variables
- Follow OWASP guidelines
- Test against common vulnerabilities
- Report security issues privately

## Accessibility

- Follow WCAG 2.1 AA standards
- Test keyboard navigation
- Ensure proper color contrast
- Add alt text for images
- Test with screen readers

## Deployment Checklist

Before a release:

- [ ] All tests passing
- [ ] Documentation updated
- [ ] CHANGELOG updated
- [ ] Version bumped
- [ ] Security review done
- [ ] Performance benchmarks okay

## Questions?

- 📚 Check [Documentation](./docs/)
- 💬 Open a [Discussion](https://github.com/ChaitanyaJoshi1769/WorldAI/discussions)
- 📧 Email maintainers

## Recognition

Contributors are recognized in:
- README.md
- CHANGELOG
- GitHub contributors page
- Announcements

---

Thank you for contributing to Atlas Worlds! 🚀
