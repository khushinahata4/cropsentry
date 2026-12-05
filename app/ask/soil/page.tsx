import { AskForm } from "../ask-form";

export const metadata = { title: "Review a soil forecast | CropSentry" };

export default function SoilReviewPage() {
  return <AskForm initialMode="soil" />;
}
