import { render, screen } from "@testing-library/react";
import HomePage from "@/app/page";

// Mock next/navigation used indirectly
jest.mock("next/navigation", () => ({
  useRouter: () => ({ push: jest.fn() }),
  usePathname: () => "/",
}));

describe("HomePage", () => {
  it("renders the headline", () => {
    render(<HomePage />);
    expect(screen.getByText(/TechStack/i)).toBeInTheDocument();
  });

  it("renders feature cards", () => {
    render(<HomePage />);
    expect(screen.getByText("FastAPI Backend")).toBeInTheDocument();
    expect(screen.getByText("PostgreSQL")).toBeInTheDocument();
  });
});
