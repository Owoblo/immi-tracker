# Contributing to Immigration Tracker

Thank you for considering contributing to the Immigration Tracker! This document provides guidelines for contributing.

## Ways to Contribute

### 1. Data Source Integration

**High Priority**:
- Implement real IRCC API/scraper for processing times
- Connect to StatsCan Web Data Service for JVWS data
- Add provincial PNP data connectors

**How to contribute**:
1. Choose a data source from `METHODOLOGY.md`
2. Create a new ingester in `data_pipeline/`
3. Follow the pattern in existing ingesters
4. Add tests
5. Update documentation

### 2. Frontend Enhancements

**Ideas**:
- Add more visualization types (scatter plots, time series comparisons)
- Improve mobile responsiveness
- Add data table views
- Implement advanced filtering
- Dark mode support

### 3. Analytics & Metrics

**Ideas**:
- Improve NOC ↔ NAICS mapping accuracy
- Add predictive models for shortage forecasting
- Implement anomaly detection for data quality
- Create composite indices for policy priority

### 4. Documentation

- Improve API documentation
- Add tutorials and use cases
- Create video walkthroughs
- Translate to French

## Development Setup

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/YOUR_USERNAME/immi-tracker.git
   cd immi-tracker
   ```

3. Start development environment:
   ```bash
   docker-compose up
   ```

4. Make changes and test:
   ```bash
   # Run backend tests
   docker-compose exec backend pytest tests/

   # Test a specific module
   docker-compose exec backend python -c "
   from data_pipeline.ircc_processing_times import IRCCProcessingTimesIngester
   result = IRCCProcessingTimesIngester().run()
   print(result)
   "
   ```

## Code Style

### Python (Backend)

- Follow PEP 8
- Use type hints where possible
- Write docstrings for functions
- Keep functions focused and small
- Use meaningful variable names

```python
def fetch_processing_times(
    program: str,
    from_date: Optional[str] = None
) -> List[ProcessingTime]:
    """
    Fetch processing time data for a specific program.

    Args:
        program: Immigration program code (e.g., 'work_permit')
        from_date: Optional start date (YYYY-MM-DD)

    Returns:
        List of processing time records

    Raises:
        ValueError: If program code is invalid
    """
    pass
```

### JavaScript/React (Frontend)

- Use functional components with hooks
- Keep components small and focused
- Use meaningful component and variable names
- Add comments for complex logic

```javascript
/**
 * Display processing time trends as a line chart
 *
 * @param {Object} filters - Active filter state
 * @returns {JSX.Element}
 */
function ProcessingTimesMonitor({ filters }) {
  // Implementation
}
```

## Testing

### Required Tests

All contributions should include tests:

1. **Unit tests** for business logic
2. **Integration tests** for API endpoints
3. **Smoke tests** for data pipelines

```python
def test_shortage_ratio_calculation():
    """Test shortage ratio is calculated correctly"""
    ratio = calculate_shortage_ratio(
        vacancies=1000,
        newcomers=200
    )
    assert ratio == 5.0
```

### Running Tests

```bash
# All tests
docker-compose exec backend pytest tests/ -v

# Specific test file
docker-compose exec backend pytest tests/test_api.py -v

# With coverage
docker-compose exec backend pytest tests/ --cov=app --cov-report=html
```

## Pull Request Process

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**:
   - Write code
   - Add tests
   - Update documentation

3. **Test thoroughly**:
   ```bash
   pytest tests/
   # Ensure all tests pass
   ```

4. **Commit with clear messages**:
   ```bash
   git commit -m "Add IRCC processing time API integration

   - Implements real-time fetching from IRCC endpoint
   - Adds retry logic and error handling
   - Includes tests for edge cases
   - Updates documentation"
   ```

5. **Push and create PR**:
   ```bash
   git push origin feature/your-feature-name
   ```
   Then create a pull request on GitHub

6. **PR Checklist**:
   - [ ] Code follows style guidelines
   - [ ] Tests added and passing
   - [ ] Documentation updated
   - [ ] No breaking changes (or clearly documented)
   - [ ] Commit messages are clear

## Reporting Issues

### Bug Reports

Include:
- **Description**: What happened vs what you expected
- **Steps to reproduce**
- **Environment**: OS, Docker version, browser
- **Logs**: Relevant error messages
- **Screenshots**: If applicable

### Feature Requests

Include:
- **Use case**: Why is this needed?
- **Proposed solution**: How should it work?
- **Alternatives considered**
- **Impact**: Who benefits?

## Code Review Process

1. Maintainers will review within 3-5 business days
2. Address feedback and update PR
3. Once approved, maintainers will merge
4. Your contribution will be acknowledged in release notes

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Questions?

- **GitHub Issues**: For bugs and features
- **Email**: info@buildcanada.org
- **Twitter**: [@BuildCanada](https://twitter.com/buildcanada)

## Recognition

Contributors will be acknowledged in:
- README.md contributors section
- Release notes
- Project website

Thank you for helping improve immigration policy analysis in Canada!
